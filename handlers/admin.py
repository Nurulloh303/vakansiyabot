import logging

from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import ADMIN_IDS
from data.regions import get_district_name, get_region_name
from database import db
from keyboards.inline import (
    admin_application_detail_kb,
    admin_applications_list_kb,
    admin_main_kb,
    admin_vacancies_list_kb,
    admin_vacancy_detail_kb,
)
from states.states import AdminAddVacancy, AdminSearch
from utils.texts import build_accept_message, build_hired_message, build_reject_message

router = Router(name="admin")
router.message.filter(F.from_user.id.in_(ADMIN_IDS))
logger = logging.getLogger(__name__)
router.callback_query.filter(F.from_user.id.in_(ADMIN_IDS))


@router.callback_query(F.data == "noop")
async def noop(callback: CallbackQuery) -> None:
    await callback.answer()


def _vacancy_detail_text(vacancy, counts: dict) -> str:
    status_text = "🟢 Ochiq" if vacancy["is_open"] else "🔴 Yopiq"
    description = f"\n📝 {vacancy['description']}" if vacancy["description"] else ""
    return (
        f"💼 <b>{vacancy['title']}</b>{description}\n\n"
        f"Holati: {status_text}\n"
        f"Jami arizalar: {counts['total']}\n"
        f"Suhbat qilinganlar: {counts['interviewed']}"
    )


_STATUS_LABELS = {
    "interviewed": "✅ Suhbat qilingan (1-bosqich o'tdi)",
    "rejected": "❌ Rad etilgan",
    "hired": "🏆 Ishga qabul qilingan",
}


def _status_label(status: str) -> str:
    return _STATUS_LABELS.get(status, "🆕 Yangi")


def _applicant_detail_text(app) -> str:
    achievements = app["achievements_text"] or (
        "🖼 rasm (sertifikat) yuborilgan" if app["achievements_photo_file_id"] else "yo'q"
    )
    return (
        f"👤 Ism familiya: {app['full_name']}\n"
        f"🎂 Yosh: {app['age']}\n"
        f"📞 Telefon: {app['phone']}\n"
        f"📍 Manzil: {get_region_name(app['region_id'])}, "
        f"{get_district_name(app['region_id'], app['district_index'])}\n"
        f"💼 Vakansiya: {app['vacancy_title']}\n"
        f"🧩 Tajriba: {app['experience']}\n"
        f"🏢 Oldingi ish joyi: {app['prev_workplace']}\n"
        f"📅 Ish kunlari: {app['work_days']}\n"
        f"⏰ Ish vaqti: {app['work_time']}\n"
        f"🏆 Yutuqlar: {achievements}\n"
        f"📌 Holat: {_status_label(app['status'])}"
    )


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("🔧 Admin panel", reply_markup=admin_main_kb())


@router.callback_query(F.data == "adm:main")
async def adm_main(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("🔧 Admin panel", reply_markup=admin_main_kb())
    await callback.answer()


@router.callback_query(F.data == "adm:vacancies")
async def adm_vacancies(callback: CallbackQuery) -> None:
    vacancies = await db.get_all_vacancies()
    if not vacancies:
        await callback.answer("Hozircha vakansiyalar yo'q.", show_alert=True)
        return
    await callback.message.edit_text(
        "📋 Vakansiyalar ro'yxati:", reply_markup=admin_vacancies_list_kb(vacancies)
    )
    await callback.answer()


@router.callback_query(F.data == "adm:add_vacancy")
async def adm_add_vacancy_start(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.message.edit_text("Yangi vakansiya nomini kiriting:")
    await state.set_state(AdminAddVacancy.title)
    await callback.answer()


@router.message(StateFilter(AdminAddVacancy.title), F.text)
async def adm_add_vacancy_title(message: Message, state: FSMContext) -> None:
    await state.update_data(title=message.text.strip())
    await message.answer(
        "Vakansiya haqida qisqacha ma'lumot kiriting (kerak bo'lmasa \"-\" yozing):"
    )
    await state.set_state(AdminAddVacancy.description)


@router.message(StateFilter(AdminAddVacancy.description), F.text)
async def adm_add_vacancy_description(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    description = None if message.text.strip() == "-" else message.text.strip()
    await db.add_vacancy(data["title"], description)
    await state.clear()
    await message.answer(f"✅ Vakansiya qo'shildi: {data['title']}", reply_markup=admin_main_kb())


@router.callback_query(F.data.startswith("adm:vac:"))
async def adm_vacancy_detail(callback: CallbackQuery) -> None:
    vacancy_id = int(callback.data.split(":")[2])
    vacancy = await db.get_vacancy(vacancy_id)
    if not vacancy:
        await callback.answer("Vakansiya topilmadi.", show_alert=True)
        return
    counts = await db.count_applications(vacancy_id)
    await callback.message.edit_text(
        _vacancy_detail_text(vacancy, counts),
        reply_markup=admin_vacancy_detail_kb(vacancy_id, bool(vacancy["is_open"])),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:toggle:"))
async def adm_toggle(callback: CallbackQuery) -> None:
    vacancy_id = int(callback.data.split(":")[2])
    await db.toggle_vacancy(vacancy_id)
    vacancy = await db.get_vacancy(vacancy_id)
    counts = await db.count_applications(vacancy_id)
    await callback.message.edit_text(
        _vacancy_detail_text(vacancy, counts),
        reply_markup=admin_vacancy_detail_kb(vacancy_id, bool(vacancy["is_open"])),
    )
    await callback.answer("Holat yangilandi.")


@router.callback_query(F.data.startswith("adm:applicants:"))
async def adm_applicants(callback: CallbackQuery) -> None:
    vacancy_id = int(callback.data.split(":")[2])
    applications = await db.get_applications_for_vacancy(vacancy_id)
    if not applications:
        await callback.answer("Bu vakansiyaga hali arizalar yo'q.", show_alert=True)
        return
    await callback.message.edit_text(
        "👥 Arizalar ro'yxati:",
        reply_markup=admin_applications_list_kb(applications, vacancy_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:app:"))
async def adm_app_detail(callback: CallbackQuery) -> None:
    app_id = int(callback.data.split(":")[2])
    app = await db.get_application(app_id)
    if not app:
        await callback.answer("Ariza topilmadi.", show_alert=True)
        return

    await callback.message.answer(_applicant_detail_text(app))
    if app["achievements_photo_file_id"]:
        await callback.bot.send_photo(
            callback.from_user.id,
            app["achievements_photo_file_id"],
            caption="🏆 Yutuq/sertifikat rasmi",
        )
    if app["video_note_file_id"]:
        await callback.bot.send_video_note(callback.from_user.id, app["video_note_file_id"])
    else:
        await callback.message.answer("🎥 Video: yuborilmagan")
    await callback.message.answer(
        "Amalni tanlang:",
        reply_markup=admin_application_detail_kb(app_id, app["vacancy_id"], app["status"]),
    )
    await callback.answer()


async def _notify_applicant(callback: CallbackQuery, app, text: str) -> None:
    try:
        await callback.bot.send_message(app["user_id"], text)
    except Exception:
        logger.exception("Nomzodga xabar yuborishda xatolik: %s", app["user_id"])


def _next_accept_step(current_status: str):
    """1-bosqich (video suhbat) va 2-bosqich (oflayn suhbat/ishga qabul) orasidagi o'tish."""
    if current_status == "interviewed":
        return "hired", build_hired_message
    return "interviewed", build_accept_message


@router.callback_query(F.data.startswith("adm:accept:"))
async def adm_accept(callback: CallbackQuery) -> None:
    app_id = int(callback.data.split(":")[2])
    app = await db.get_application(app_id)
    if not app:
        await callback.answer("Ariza topilmadi.", show_alert=True)
        return
    if app["status"] == "hired":
        await callback.answer("🏆 Bu nomzod allaqachon ishga qabul qilingan.", show_alert=True)
        return
    new_status, message_builder = _next_accept_step(app["status"])
    await db.update_application_status(app_id, new_status)
    await _notify_applicant(callback, app, message_builder(app["vacancy_title"]))
    alert = (
        "🏆 Ishga qabul qilindi va nomzodga xabar yuborildi."
        if new_status == "hired"
        else "✅ 1-bosqichdan o'tdi deb belgilandi va nomzodga xabar yuborildi."
    )
    await callback.answer(alert, show_alert=True)


@router.callback_query(F.data.startswith("adm:reject:"))
async def adm_reject(callback: CallbackQuery) -> None:
    app_id = int(callback.data.split(":")[2])
    app = await db.get_application(app_id)
    if not app:
        await callback.answer("Ariza topilmadi.", show_alert=True)
        return
    await db.update_application_status(app_id, "rejected")
    await _notify_applicant(callback, app, build_reject_message(app["vacancy_title"]))
    await callback.answer("❌ Rad etildi deb belgilandi va nomzodga xabar yuborildi.", show_alert=True)


@router.callback_query(F.data.startswith("adm:delete:"))
async def adm_delete(callback: CallbackQuery) -> None:
    app_id = int(callback.data.split(":")[2])
    await db.delete_application(app_id)
    await callback.answer("🗑 Ariza o'chirildi.", show_alert=True)


@router.callback_query(F.data.startswith("appnotif:accept:"))
async def notif_accept(callback: CallbackQuery) -> None:
    app_id = int(callback.data.split(":")[2])
    app = await db.get_application(app_id)
    if not app:
        await callback.answer("Ariza topilmadi.", show_alert=True)
        return
    if app["status"] == "hired":
        await callback.answer("🏆 Bu nomzod allaqachon ishga qabul qilingan.", show_alert=True)
        return
    new_status, message_builder = _next_accept_step(app["status"])
    await db.update_application_status(app_id, new_status)
    await _notify_applicant(callback, app, message_builder(app["vacancy_title"]))
    await callback.message.edit_reply_markup(reply_markup=None)
    result_text = (
        f"🏆 Ariza #{app_id} ishga qabul qilindi va nomzodga xabar yuborildi."
        if new_status == "hired"
        else f"✅ Ariza #{app_id} \"1-bosqichdan otganlar\" qatoriga qo'shildi va nomzodga xabar yuborildi."
    )
    await callback.message.answer(result_text)
    await callback.answer()


@router.callback_query(F.data.startswith("appnotif:reject:"))
async def notif_reject(callback: CallbackQuery) -> None:
    app_id = int(callback.data.split(":")[2])
    app = await db.get_application(app_id)
    if not app:
        await callback.answer("Ariza topilmadi.", show_alert=True)
        return
    await db.update_application_status(app_id, "rejected")
    await _notify_applicant(callback, app, build_reject_message(app["vacancy_title"]))
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"❌ Ariza #{app_id} rad etildi va nomzodga xabar yuborildi.")
    await callback.answer()


@router.callback_query(F.data.startswith("appnotif:delete:"))
async def notif_delete(callback: CallbackQuery) -> None:
    app_id = int(callback.data.split(":")[2])
    await db.delete_application(app_id)
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"🗑 Ariza #{app_id} o'chirildi.")
    await callback.answer()


@router.callback_query(F.data == "adm:search")
async def adm_search_start(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.message.edit_text(
        "Qidirmoqchi bo'lgan telefon raqamni kiriting (masalan: 901234567):"
    )
    await state.set_state(AdminSearch.phone)
    await callback.answer()


@router.message(StateFilter(AdminSearch.phone), F.text)
async def adm_search_phone(message: Message, state: FSMContext) -> None:
    query = message.text.strip()
    users = await db.find_users_by_phone(query)
    await state.clear()

    if not users:
        await message.answer("Hech qanday foydalanuvchi topilmadi.", reply_markup=admin_main_kb())
        return

    for user in users:
        apps = await db.get_applications_for_user(user["user_id"])
        text = (
            f"👤 Ism familiya: {user['full_name']}\n"
            f"🎂 Yosh: {user['age']}\n"
            f"📞 Telefon: {user['phone']}\n"
            f"📍 Manzil: {get_region_name(user['region_id'])}, "
            f"{get_district_name(user['region_id'], user['district_index'])}\n\n"
        )
        if apps:
            text += "📄 Arizalari:\n"
            for a in apps:
                mark = "✅" if a["status"] == "interviewed" else "🆕"
                text += f"{mark} {a['vacancy_title']} — {a['experience']}\n"
        else:
            text += "Hali arizalari yo'q."
        await message.answer(text)

    await message.answer("Qidiruv yakunlandi.", reply_markup=admin_main_kb())
