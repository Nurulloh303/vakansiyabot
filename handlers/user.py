import logging

from aiogram import F, Router
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import ADMIN_IDS
from data.regions import get_district_name, get_region_name
from database import db
from keyboards.inline import (
    confirm_kb,
    districts_kb,
    notify_admin_kb,
    regions_kb,
    vacancies_kb,
    video_note_kb,
    work_time_kb,
)
from states.states import ApplyFlow
from utils.texts import VIDEO_INSTRUCTIONS
from utils.validators import normalize_phone, parse_age

router = Router(name="user")
logger = logging.getLogger(__name__)


async def _show_vacancies(message: Message, state: FSMContext) -> bool:
    vacancies = await db.get_open_vacancies()
    if not vacancies:
        await message.answer("Hozircha ochiq vakansiyalar mavjud emas. Keyinroq qayta urinib ko'ring.")
        await state.clear()
        return False
    await message.answer(
        "Quyidagi vakansiyalardan birini tanlang:",
        reply_markup=vacancies_kb(vacancies),
    )
    await state.set_state(ApplyFlow.vacancy)
    return True


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = await db.get_user(message.from_user.id)
    if user:
        await state.update_data(
            full_name=user["full_name"],
            age=user["age"],
            phone=user["phone"],
            region_id=user["region_id"],
            district_index=user["district_index"],
        )
        await message.answer(
            f"Assalomu alaykum, {user['full_name']}! Qaytganingizdan xursandmiz."
        )
        await _show_vacancies(message, state)
        return

    await message.answer(
        "Assalomu alaykum! Vakansiyalar botiga xush kelibsiz.\n\n"
        "Ro'yxatdan o'tish uchun ism va familiyangizni kiriting:"
    )
    await state.set_state(ApplyFlow.full_name)


@router.message(StateFilter(ApplyFlow.full_name), F.text)
async def process_full_name(message: Message, state: FSMContext) -> None:
    full_name = message.text.strip()
    if len(full_name) < 3:
        await message.answer("Iltimos, to'liq ism va familiyangizni kiriting.")
        return
    await state.update_data(full_name=full_name)
    await message.answer("Yoshingizni kiriting (masalan: 25):")
    await state.set_state(ApplyFlow.age)


@router.message(StateFilter(ApplyFlow.age), F.text)
async def process_age(message: Message, state: FSMContext) -> None:
    age = parse_age(message.text)
    if age is None:
        await message.answer("Yoshingizni to'g'ri kiriting (14 dan 80 gacha son bilan):")
        return
    await state.update_data(age=age)
    await message.answer(
        "Telefon raqamingizni kiriting (masalan: +998901234567):"
    )
    await state.set_state(ApplyFlow.phone)


@router.message(StateFilter(ApplyFlow.phone), F.text)
async def process_phone(message: Message, state: FSMContext) -> None:
    phone = normalize_phone(message.text)
    if not phone:
        await message.answer(
            "Telefon raqam noto'g'ri formatda. Iltimos, qaytadan kiriting "
            "(masalan: +998901234567 yoki 901234567):"
        )
        return
    await state.update_data(phone=phone)
    await message.answer("Qaysi viloyatdan ekanligingizni tanlang:", reply_markup=regions_kb())
    await state.set_state(ApplyFlow.region)


@router.callback_query(StateFilter(ApplyFlow.region), F.data.startswith("reg:"))
async def process_region(callback: CallbackQuery, state: FSMContext) -> None:
    region_id = callback.data.split(":", 1)[1]
    await state.update_data(region_id=region_id)
    await callback.message.edit_text(
        f"Viloyat: {get_region_name(region_id)}\n\nEndi tumaningizni tanlang:",
        reply_markup=districts_kb(region_id),
    )
    await state.set_state(ApplyFlow.district)
    await callback.answer()


@router.callback_query(StateFilter(ApplyFlow.district), F.data == "back:region")
async def back_to_region(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.message.edit_text(
        "Qaysi viloyatdan ekanligingizni tanlang:", reply_markup=regions_kb()
    )
    await state.set_state(ApplyFlow.region)
    await callback.answer()


@router.callback_query(StateFilter(ApplyFlow.district), F.data.startswith("dist:"))
async def process_district(callback: CallbackQuery, state: FSMContext) -> None:
    _, region_id, index_str = callback.data.split(":", 2)
    district_index = int(index_str)
    await state.update_data(region_id=region_id, district_index=district_index)

    data = await state.get_data()
    await db.upsert_user(
        user_id=callback.from_user.id,
        full_name=data["full_name"],
        age=data["age"],
        phone=data["phone"],
        region_id=region_id,
        district_index=district_index,
    )

    await callback.message.edit_text(
        f"Manzil: {get_region_name(region_id)}, {get_district_name(region_id, district_index)}\n\n"
        "Ro'yxatdan muvaffaqiyatli o'tdingiz! ✅"
    )
    await callback.answer()
    await _show_vacancies(callback.message, state)


@router.callback_query(StateFilter(ApplyFlow.vacancy), F.data.startswith("vac:"))
async def process_vacancy(callback: CallbackQuery, state: FSMContext) -> None:
    vacancy_id = int(callback.data.split(":", 1)[1])
    vacancy = await db.get_vacancy(vacancy_id)
    if not vacancy or not vacancy["is_open"]:
        await callback.answer("Bu vakansiya endi mavjud emas.", show_alert=True)
        return

    await state.update_data(vacancy_id=vacancy_id, vacancy_title=vacancy["title"])
    await callback.message.edit_text(f"Tanlangan vakansiya: {vacancy['title']}")
    await callback.message.answer(
        f"«{vacancy['title']}» yo'nalishi bo'yicha qancha ish tajribangiz borligini yozing:"
    )
    await state.set_state(ApplyFlow.experience)
    await callback.answer()


@router.message(StateFilter(ApplyFlow.experience), F.text)
async def process_experience(message: Message, state: FSMContext) -> None:
    experience = message.text.strip()
    if not experience:
        await message.answer("Iltimos, tajribangiz haqida qisqacha yozing:")
        return
    await state.update_data(experience=experience)
    await message.answer(
        "Avval qayerda ishlaganingizni yozing (ishlamagan bo'lsangiz \"yo'q\" deb yozing):"
    )
    await state.set_state(ApplyFlow.prev_workplace)


@router.message(StateFilter(ApplyFlow.prev_workplace), F.text)
async def process_prev_workplace(message: Message, state: FSMContext) -> None:
    await state.update_data(prev_workplace=message.text.strip())
    await message.answer(
        "Qaysi kunlari ishlay olasiz? (masalan: Dushanbadan Shanbagacha):"
    )
    await state.set_state(ApplyFlow.work_days)


@router.message(StateFilter(ApplyFlow.work_days), F.text)
async def process_work_days(message: Message, state: FSMContext) -> None:
    work_days = message.text.strip()
    if not work_days:
        await message.answer("Iltimos, qaysi kunlari ishlay olishingizni yozing:")
        return
    await state.update_data(work_days=work_days)
    await message.answer("Qaysi vaqtda ishlay olasiz?", reply_markup=work_time_kb())
    await state.set_state(ApplyFlow.work_time)


@router.callback_query(StateFilter(ApplyFlow.work_time), F.data.startswith("wt:"))
async def process_work_time(callback: CallbackQuery, state: FSMContext) -> None:
    work_time = callback.data.split(":", 1)[1]
    await state.update_data(work_time=work_time)
    await callback.message.edit_text(f"Ish vaqti: {work_time}")
    await callback.message.answer(
        "Erishgan yutuqlaringiz bo'lsa yozing yoki sertifikat/diplom rasmini yuboring.\n"
        "Bo'lmasa \"yo'q\" deb yozing:"
    )
    await state.set_state(ApplyFlow.achievements)
    await callback.answer()


@router.message(StateFilter(ApplyFlow.achievements), F.photo)
async def process_achievements_photo(message: Message, state: FSMContext) -> None:
    await state.update_data(
        achievements_photo_file_id=message.photo[-1].file_id,
        achievements_text=(message.caption or "").strip() or None,
    )
    await message.answer(VIDEO_INSTRUCTIONS, reply_markup=video_note_kb())
    await state.set_state(ApplyFlow.video_note)


@router.message(StateFilter(ApplyFlow.achievements), F.text)
async def process_achievements_text(message: Message, state: FSMContext) -> None:
    text = message.text.strip()
    await state.update_data(
        achievements_text=None if text.lower() == "yo'q" else text,
        achievements_photo_file_id=None,
    )
    await message.answer(VIDEO_INSTRUCTIONS, reply_markup=video_note_kb())
    await state.set_state(ApplyFlow.video_note)


async def _go_to_confirm(answer, state: FSMContext) -> None:
    data = await state.get_data()

    achievements_display = data.get("achievements_text") or (
        "🖼 rasm (sertifikat) yuborildi" if data.get("achievements_photo_file_id") else "yo'q"
    )
    video_display = "✅ qabul qilindi" if data.get("video_note_file_id") else "➖ yuborilmadi"
    summary = (
        "Quyidagi ma'lumotlaringizni tekshiring:\n\n"
        f"👤 Ism familiya: {data['full_name']}\n"
        f"🎂 Yosh: {data['age']}\n"
        f"📞 Telefon: {data['phone']}\n"
        f"📍 Manzil: {get_region_name(data['region_id'])}, "
        f"{get_district_name(data['region_id'], data['district_index'])}\n"
        f"💼 Vakansiya: {data['vacancy_title']}\n"
        f"🧩 Tajriba: {data['experience']}\n"
        f"🏢 Oldingi ish joyi: {data['prev_workplace']}\n"
        f"📅 Ish kunlari: {data['work_days']}\n"
        f"⏰ Ish vaqti: {data['work_time']}\n"
        f"🏆 Yutuqlar: {achievements_display}\n"
        f"🎥 Video: {video_display}\n\n"
        "Ma'lumotlar to'g'rimi?"
    )
    await answer(summary, reply_markup=confirm_kb())
    await state.set_state(ApplyFlow.confirm)


@router.message(StateFilter(ApplyFlow.video_note), F.video_note)
async def process_video_note(message: Message, state: FSMContext) -> None:
    await state.update_data(video_note_file_id=message.video_note.file_id)
    await _go_to_confirm(message.answer, state)


@router.callback_query(StateFilter(ApplyFlow.video_note), F.data == "video:skip")
async def process_video_skip(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(video_note_file_id="")
    await callback.message.edit_reply_markup(reply_markup=None)
    await _go_to_confirm(callback.message.answer, state)
    await callback.answer("Video o'tkazib yuborildi.")


@router.message(StateFilter(ApplyFlow.video_note))
async def process_wrong_video(message: Message) -> None:
    await message.answer(
        "Iltimos, aynan dumaloq video (video message) formatida yuboring. "
        "Telegramda kamera tugmasini bosib turib doira shaklidagi videoni yozib yuboring.\n\n"
        "Video yubormoqchi bo'lmasangiz, yuqoridagi \"⏭ O'tkazib yuborish\" tugmasini bosing."
    )


@router.callback_query(StateFilter(ApplyFlow.confirm), F.data == "conf:no")
async def confirm_no(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("Ma'lumotlar bekor qilindi. Boshidan boshlaymiz.")
    await callback.message.answer("Ism va familiyangizni kiriting:")
    await state.set_state(ApplyFlow.full_name)
    await callback.answer()


@router.callback_query(StateFilter(ApplyFlow.confirm), F.data == "conf:yes")
async def confirm_yes(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()

    achievements_text = data.get("achievements_text")
    achievements_photo_file_id = data.get("achievements_photo_file_id")
    video_note_file_id = data.get("video_note_file_id", "")

    app_id = await db.create_application(
        user_id=callback.from_user.id,
        vacancy_id=data["vacancy_id"],
        experience=data["experience"],
        prev_workplace=data["prev_workplace"],
        work_days=data["work_days"],
        work_time=data["work_time"],
        achievements_text=achievements_text,
        achievements_photo_file_id=achievements_photo_file_id,
        video_note_file_id=video_note_file_id,
    )

    await callback.message.edit_text(
        "✅ Arizangiz muvaffaqiyatli qabul qilindi! Tez orada siz bilan bog'lanamiz."
    )
    await callback.answer()
    await state.clear()

    achievements_display = achievements_text or (
        "🖼 rasm (sertifikat) yuborildi" if achievements_photo_file_id else "yo'q"
    )
    admin_text = (
        "🆕 <b>Yangi ariza!</b>\n\n"
        f"👤 Ism familiya: {data['full_name']}\n"
        f"🎂 Yosh: {data['age']}\n"
        f"📞 Telefon: {data['phone']}\n"
        f"📍 Manzil: {get_region_name(data['region_id'])}, "
        f"{get_district_name(data['region_id'], data['district_index'])}\n"
        f"💼 Vakansiya: {data['vacancy_title']}\n"
        f"🧩 Tajriba: {data['experience']}\n"
        f"🏢 Oldingi ish joyi: {data['prev_workplace']}\n"
        f"📅 Ish kunlari: {data['work_days']}\n"
        f"⏰ Ish vaqti: {data['work_time']}\n"
        f"🏆 Yutuqlar: {achievements_display}"
    )

    bot = callback.bot
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, admin_text)
            if achievements_photo_file_id:
                await bot.send_photo(admin_id, achievements_photo_file_id, caption="🏆 Yutuq/sertifikat rasmi")
            if video_note_file_id:
                await bot.send_video_note(admin_id, video_note_file_id)
            else:
                await bot.send_message(admin_id, "🎥 Video: yuborilmagan")
            await bot.send_message(
                admin_id,
                f"Ariza #{app_id} bo'yicha qaror qabul qiling:",
                reply_markup=notify_admin_kb(app_id),
            )
        except Exception:
            logger.exception("Adminga xabar yuborishda xatolik: %s", admin_id)
