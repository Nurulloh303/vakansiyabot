VIDEO_INSTRUCTIONS = """📹 1-BOSQICH — ONLAYN VIDEO SUHBAT

Hurmatli nomzod!

Ishga qabul qilish jarayoni 2 bosqichda amalga oshiriladi:

1️⃣ Onlayn video suhbat
2️⃣ Oflayn suhbat va test sinovi

Dastlab sizdan 1 daqiqalik video orqali o'zingizni tanishtirishingizni so'raymiz.

ℹ️ Bu bosqich ixtiyoriy — istasangiz video yuborasiz, istamasangiz pastdagi "⏭ O'tkazib yuborish" tugmasini bosib davom etishingiz mumkin.

❗️ Video talablari:

✅ Video davomiyligi — 1 daqiqagacha
✅ Yuzingiz aniq ko'rinishi kerak
✅ Video montajsiz va tahrir qilinmagan bo'lishi kerak
✅ Ovozingiz aniq eshitilishi muhim
✅ Videoni Telegram orqali dumaloq video (video message) formatida yuborishingiz mumkin

🎯 Videoda quyidagi savollarga qisqa va aniq javob bering:

— Qanday yutuqlaringiz bor?
— Ushbu vakansiyaga qaysi jihatlaringiz mos deb o'ylaysiz?
— Qanday ish tajribangiz bor?
— Nima uchun bizning jamoamizga qo'shilishni xohlaysiz?

📌 2-BOSQICH — OFLAYN SUHBAT VA TEST

Onlayn video suhbatdan muvaffaqiyatli o'tgan nomzodlar oflayn suhbatga taklif qilinadi.

Oflayn bosqichda:

📝 Vakansiyaga mos yo'nalish bo'yicha test sinovi topshiriladi
🤝 Rahbariyat bilan yuzma-yuz suhbat o'tkaziladi
📋 Ish vazifalari va talablar tushuntiriladi
⏰ Ish grafigi haqida ma'lumot beriladi
💰 Maosh va bonus tizimi muhokama qilinadi
📈 Rivojlanish va karyera imkoniyatlari haqida ma'lumot beriladi

⚠️ Eslatma: Tanishtiruv uchun boshqa rasm, audio yoki video materiallar yuborish arizangizni ko'rib chiqish muddatini uzaytirishi mumkin.

Video yubormoqchi bo'lsangiz, pastdagi kabi 🔴 DUMALOQ VIDEO (video message) formatida yuboring. Yubormaslikni istasangiz — "⏭ O'tkazib yuborish" tugmasini bosing.

Suhbatda omad tilaymiz! 🤝"""


def build_accept_message(vacancy_title: str) -> str:
    return (
        "🎉 <b>Tabriklaymiz!</b>\n\n"
        f"Siz «{vacancy_title}» lavozimi bo'yicha 1-bosqichdan (video suhbat) "
        "muvaffaqiyatli o'tdingiz!\n\n"
        "Tez orada siz bilan oflayn suhbat va test sinovi vaqti bo'yicha bog'lanamiz.\n\n"
        "Omad tilaymiz! 🤝"
    )


def build_hired_message(vacancy_title: str) -> str:
    return (
        "🎉 <b>Tabriklaymiz!</b>\n\n"
        f"Siz «{vacancy_title}» lavozimiga ishga qabul qilindingiz!\n\n"
        "Ertangi kundan boshlab ish faoliyatingizni boshlashingiz mumkin — "
        "sizga 1 (bir) oylik sinov muddati belgilanadi.\n\n"
        "Jamoamizga xush kelibsiz! 🤝"
    )


def build_reject_message(vacancy_title: str) -> str:
    return (
        "Hurmatli nomzod,\n\n"
        f"«{vacancy_title}» lavozimiga bildirgan qiziqishingiz uchun tashakkur bildiramiz.\n\n"
        "Afsuski, hozirgi bosqichda sizning nomzodingiz tanlab olinmadi. "
        "Kelajakda e'lon qilinadigan boshqa vakansiyalarimizga ham murojaat qilishingizdan "
        "mamnun bo'lamiz.\n\n"
        "Vaqtingiz va qiziqishingiz uchun rahmat! 🙏"
    )
