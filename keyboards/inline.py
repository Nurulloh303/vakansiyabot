from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from data.regions import REGIONS


def regions_kb():
    builder = InlineKeyboardBuilder()
    for region_id, region in REGIONS.items():
        builder.button(text=region["name"], callback_data=f"reg:{region_id}")
    builder.adjust(2)
    return builder.as_markup()


def districts_kb(region_id: str):
    builder = InlineKeyboardBuilder()
    region = REGIONS[region_id]
    for index, district_name in enumerate(region["districts"]):
        builder.button(text=district_name, callback_data=f"dist:{region_id}:{index}")
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back:region"))
    return builder.as_markup()


def vacancies_kb(vacancies):
    builder = InlineKeyboardBuilder()
    for v in vacancies:
        builder.button(text=v["title"], callback_data=f"vac:{v['id']}")
    builder.adjust(1)
    return builder.as_markup()


def work_time_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="🌅 08:00 - 13:00", callback_data="wt:08:00-13:00")
    builder.button(text="🌇 13:00 - 18:00", callback_data="wt:13:00-18:00")
    builder.button(text="🕐 To'liq ish kuni", callback_data="wt:To'liq ish kuni")
    builder.adjust(1)
    return builder.as_markup()


def video_note_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="⏭ O'tkazib yuborish", callback_data="video:skip")
    builder.adjust(1)
    return builder.as_markup()


def confirm_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Ha, to'g'ri", callback_data="conf:yes")
    builder.button(text="🔄 Yo'q, qaytadan", callback_data="conf:no")
    builder.adjust(1)
    return builder.as_markup()


def notify_admin_kb(app_id: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Qabul qilindi", callback_data=f"appnotif:accept:{app_id}")
    builder.button(text="❌ Qabul qilinmadi", callback_data=f"appnotif:reject:{app_id}")
    builder.button(text="🗑 O'chirish", callback_data=f"appnotif:delete:{app_id}")
    builder.adjust(1)
    return builder.as_markup()


# ---------- admin ----------

def admin_main_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="📋 Vakansiyalar", callback_data="adm:vacancies")
    builder.button(text="➕ Vakansiya qo'shish", callback_data="adm:add_vacancy")
    builder.button(text="🔍 Qidiruv (telefon)", callback_data="adm:search")
    builder.adjust(1)
    return builder.as_markup()


def admin_vacancies_list_kb(vacancies):
    builder = InlineKeyboardBuilder()
    for v in vacancies:
        status = "🟢" if v["is_open"] else "🔴"
        builder.button(text=f"{status} {v['title']}", callback_data=f"adm:vac:{v['id']}")
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adm:main"))
    return builder.as_markup()


def admin_vacancy_detail_kb(vacancy_id: int, is_open: bool):
    builder = InlineKeyboardBuilder()
    toggle_text = "🔴 Yopish" if is_open else "🟢 Ochish"
    builder.button(text=toggle_text, callback_data=f"adm:toggle:{vacancy_id}")
    builder.button(text="👥 Arizalar ro'yxati", callback_data=f"adm:applicants:{vacancy_id}")
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adm:vacancies"))
    return builder.as_markup()


_LIST_STATUS_MARKS = {"interviewed": "✅", "rejected": "❌", "hired": "🏆"}


def admin_applications_list_kb(applications, vacancy_id: int):
    builder = InlineKeyboardBuilder()
    for a in applications:
        mark = _LIST_STATUS_MARKS.get(a["status"], "🆕")
        builder.button(text=f"{mark} {a['full_name']}", callback_data=f"adm:app:{a['id']}")
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"adm:vac:{vacancy_id}"))
    return builder.as_markup()


def admin_application_detail_kb(app_id: int, vacancy_id: int, status: str = "new"):
    builder = InlineKeyboardBuilder()
    if status == "hired":
        builder.button(text="🏆 Ishga qabul qilingan", callback_data="noop")
    elif status == "interviewed":
        builder.button(text="✅ Ishga qabul qilindi (2-bosqich)", callback_data=f"adm:accept:{app_id}")
        builder.button(text="❌ Qabul qilinmadi", callback_data=f"adm:reject:{app_id}")
    else:
        builder.button(text="✅ Qabul qilindi (1-bosqich)", callback_data=f"adm:accept:{app_id}")
        builder.button(text="❌ Qabul qilinmadi", callback_data=f"adm:reject:{app_id}")
    builder.button(text="🗑 O'chirish", callback_data=f"adm:delete:{app_id}")
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"adm:applicants:{vacancy_id}"))
    return builder.as_markup()
