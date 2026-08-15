"""O'zbekiston Respublikasi viloyatlari va tumanlari (shaharlari) ro'yxati."""

REGIONS = {
    "qr": {
        "name": "Qoraqalpog'iston Respublikasi",
        "districts": [
            "Nukus shahri", "Amudaryo", "Beruniy", "Chimboy", "Ellikqal'a",
            "Kegeyli", "Mo'ynoq", "Nukus tumani", "Qanliko'l", "Qo'ng'irot",
            "Qorao'zak", "Shumanay", "Taxtako'pir", "To'rtko'l", "Xo'jayli",
        ],
    },
    "and": {
        "name": "Andijon viloyati",
        "districts": [
            "Andijon shahri", "Andijon tumani", "Asaka", "Baliqchi", "Bo'z",
            "Buloqboshi", "Izboskan", "Jalaquduq", "Marhamat", "Oltinko'l",
            "Paxtaobod", "Qo'rg'ontepa", "Shahrixon", "Ulug'nor", "Xo'jaobod",
            "Xonobod shahri",
        ],
    },
    "bux": {
        "name": "Buxoro viloyati",
        "districts": [
            "Buxoro shahri", "Buxoro tumani", "G'ijduvon", "Jondor",
            "Kogon shahri", "Kogon tumani", "Olot", "Peshku", "Qorako'l",
            "Qorovulbozor", "Romitan", "Shofirkon", "Vobkent",
        ],
    },
    "far": {
        "name": "Farg'ona viloyati",
        "districts": [
            "Farg'ona shahri", "Farg'ona tumani", "Marg'ilon shahri",
            "Qo'qon shahri", "Oltiariq", "Bag'dod", "Beshariq", "Buvayda",
            "Dang'ara", "Furqat", "Yozyovon", "Quva", "Qo'shtepa", "Rishton",
            "So'x", "Toshloq", "Uchko'prik",
        ],
    },
    "jiz": {
        "name": "Jizzax viloyati",
        "districts": [
            "Jizzax shahri", "Arnasoy", "Baxmal", "Do'stlik", "Forish",
            "G'allaorol", "Mirzacho'l", "Paxtakor", "Sharof Rashidov",
            "Yangiobod", "Zafarobod", "Zarbdor", "Zomin",
        ],
    },
    "xor": {
        "name": "Xorazm viloyati",
        "districts": [
            "Urganch shahri", "Urganch tumani", "Bog'ot", "Gurlan",
            "Xazorasp", "Xonqa", "Qo'shko'pir", "Shovot", "Yangiariq",
            "Yangibozor", "Xiva shahri", "Xiva tumani",
        ],
    },
    "nam": {
        "name": "Namangan viloyati",
        "districts": [
            "Namangan shahri", "Namangan tumani", "Chortoq", "Chust",
            "Kosonsoy", "Mingbuloq", "Norin", "Pop", "To'raqo'rg'on",
            "Uychi", "Uchqo'rg'on", "Yangiqo'rg'on",
        ],
    },
    "nav": {
        "name": "Navoiy viloyati",
        "districts": [
            "Navoiy shahri", "Zarafshon shahri", "Konimex", "Karmana",
            "Qiziltepa", "Xatirchi", "Nurota", "Tomdi", "Uchquduq",
            "Navbahor",
        ],
    },
    "qash": {
        "name": "Qashqadaryo viloyati",
        "districts": [
            "Qarshi shahri", "Qarshi tumani", "Shahrisabz shahri",
            "Shahrisabz tumani", "Chiroqchi", "Dehqonobod", "G'uzor",
            "Kasbi", "Kitob", "Koson", "Mirishkor", "Muborak", "Nishon",
            "Yakkabog'", "Qamashi",
        ],
    },
    "sam": {
        "name": "Samarqand viloyati",
        "districts": [
            "Samarqand shahri", "Samarqand tumani", "Kattaqo'rg'on shahri",
            "Kattaqo'rg'on tumani", "Bulung'ur", "Ishtixon", "Jomboy",
            "Narpay", "Nurobod", "Oqdaryo", "Payariq", "Pastdarg'om",
            "Paxtachi", "Toyloq", "Urgut",
        ],
    },
    "sir": {
        "name": "Sirdaryo viloyati",
        "districts": [
            "Guliston shahri", "Guliston tumani", "Boyovut", "Sardoba",
            "Sayxunobod", "Sirdaryo", "Xovos", "Yangiyer", "Shirin",
            "Mirzaobod", "Oqoltin",
        ],
    },
    "sur": {
        "name": "Surxondaryo viloyati",
        "districts": [
            "Termiz shahri", "Termiz tumani", "Angor", "Bandixon", "Boysun",
            "Denov", "Jarqo'rg'on", "Muzrabot", "Oltinsoy", "Qiziriq",
            "Qumqo'rg'on", "Sariosiyo", "Sherobod", "Sho'rchi", "Uzun",
        ],
    },
    "tvl": {
        "name": "Toshkent viloyati",
        "districts": [
            "Nurafshon shahri", "Angren shahri", "Olmaliq shahri",
            "Chirchiq shahri", "Bekobod", "Bo'ka", "Bo'stonliq", "Chinoz",
            "Ohangaron", "Oqqo'rg'on", "Parkent", "Piskent", "Quyichirchiq",
            "Toshkent tumani", "O'rtachirchiq", "Yangiyo'l", "Yuqorichirchiq",
            "Zangiota",
        ],
    },
    "tsh": {
        "name": "Toshkent shahri",
        "districts": [
            "Bektemir", "Chilonzor", "Mirobod", "Mirzo Ulug'bek", "Sergeli",
            "Shayxontohur", "Olmazor", "Uchtepa", "Yakkasaroy", "Yashnobod",
            "Yunusobod", "Yangihayot",
        ],
    },
}


def get_region_name(region_id: str) -> str:
    region = REGIONS.get(region_id)
    return region["name"] if region else ""


def get_district_name(region_id: str, district_index: int) -> str:
    region = REGIONS.get(region_id)
    if not region:
        return ""
    try:
        return region["districts"][district_index]
    except IndexError:
        return ""
