import aiosqlite

from config import DB_PATH

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    age INTEGER NOT NULL,
    phone TEXT NOT NULL,
    region_id TEXT NOT NULL,
    district_index INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vacancies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    is_open INTEGER NOT NULL DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    vacancy_id INTEGER NOT NULL,
    experience TEXT NOT NULL,
    prev_workplace TEXT NOT NULL DEFAULT '',
    work_days TEXT NOT NULL DEFAULT '',
    work_time TEXT NOT NULL DEFAULT '',
    achievements_text TEXT,
    achievements_photo_file_id TEXT,
    video_note_file_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (user_id),
    FOREIGN KEY (vacancy_id) REFERENCES vacancies (id)
);
"""

_APPLICATION_COLUMNS = {
    "prev_workplace": "TEXT NOT NULL DEFAULT ''",
    "work_days": "TEXT NOT NULL DEFAULT ''",
    "work_time": "TEXT NOT NULL DEFAULT ''",
    "achievements_text": "TEXT",
    "achievements_photo_file_id": "TEXT",
}


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(_SCHEMA)
        await db.commit()

        cur = await db.execute("PRAGMA table_info(applications)")
        existing_columns = {row[1] for row in await cur.fetchall()}
        for column, definition in _APPLICATION_COLUMNS.items():
            if column not in existing_columns:
                await db.execute(
                    f"ALTER TABLE applications ADD COLUMN {column} {definition}"
                )
        await db.commit()


# ---------- users ----------

async def upsert_user(user_id: int, full_name: str, age: int, phone: str,
                       region_id: str, district_index: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        await db.execute(
            """
            INSERT INTO users (user_id, full_name, age, phone, region_id, district_index)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                full_name=excluded.full_name,
                age=excluded.age,
                phone=excluded.phone,
                region_id=excluded.region_id,
                district_index=excluded.district_index
            """,
            (user_id, full_name, age, phone, region_id, district_index),
        )
        await db.commit()


async def get_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        return await cur.fetchone()


async def find_users_by_phone(phone: str):
    like = f"%{phone}%"
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM users WHERE phone LIKE ? ORDER BY created_at DESC",
            (like,),
        )
        return await cur.fetchall()


# ---------- vacancies ----------

async def add_vacancy(title: str, description: str | None) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "INSERT INTO vacancies (title, description) VALUES (?, ?)",
            (title, description),
        )
        await db.commit()
        return cur.lastrowid


async def get_vacancy(vacancy_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM vacancies WHERE id = ?", (vacancy_id,))
        return await cur.fetchone()


async def get_all_vacancies():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM vacancies ORDER BY id DESC")
        return await cur.fetchall()


async def get_open_vacancies():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM vacancies WHERE is_open = 1 ORDER BY id DESC"
        )
        return await cur.fetchall()


async def toggle_vacancy(vacancy_id: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        await db.execute(
            "UPDATE vacancies SET is_open = 1 - is_open WHERE id = ?",
            (vacancy_id,),
        )
        await db.commit()


# ---------- applications ----------

async def create_application(user_id: int, vacancy_id: int, experience: str,
                              prev_workplace: str, work_days: str, work_time: str,
                              achievements_text: str | None,
                              achievements_photo_file_id: str | None,
                              video_note_file_id: str) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            """
            INSERT INTO applications (
                user_id, vacancy_id, experience, prev_workplace, work_days,
                work_time, achievements_text, achievements_photo_file_id,
                video_note_file_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id, vacancy_id, experience, prev_workplace, work_days,
                work_time, achievements_text, achievements_photo_file_id,
                video_note_file_id,
            ),
        )
        await db.commit()
        return cur.lastrowid


async def get_application(app_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            """
            SELECT a.*, u.full_name, u.age, u.phone, u.region_id, u.district_index,
                   v.title AS vacancy_title
            FROM applications a
            JOIN users u ON u.user_id = a.user_id
            JOIN vacancies v ON v.id = a.vacancy_id
            WHERE a.id = ?
            """,
            (app_id,),
        )
        return await cur.fetchone()


async def get_applications_for_vacancy(vacancy_id: int, status: str | None = None):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        if status:
            cur = await db.execute(
                """
                SELECT a.*, u.full_name, u.phone
                FROM applications a
                JOIN users u ON u.user_id = a.user_id
                WHERE a.vacancy_id = ? AND a.status = ?
                ORDER BY a.created_at DESC
                """,
                (vacancy_id, status),
            )
        else:
            cur = await db.execute(
                """
                SELECT a.*, u.full_name, u.phone
                FROM applications a
                JOIN users u ON u.user_id = a.user_id
                WHERE a.vacancy_id = ?
                ORDER BY a.created_at DESC
                """,
                (vacancy_id,),
            )
        return await cur.fetchall()


async def get_applications_for_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            """
            SELECT a.*, v.title AS vacancy_title
            FROM applications a
            JOIN vacancies v ON v.id = a.vacancy_id
            WHERE a.user_id = ?
            ORDER BY a.created_at DESC
            """,
            (user_id,),
        )
        return await cur.fetchall()


async def count_applications(vacancy_id: int) -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT COUNT(*) AS c FROM applications WHERE vacancy_id = ?",
            (vacancy_id,),
        )
        total = (await cur.fetchone())["c"]
        cur = await db.execute(
            "SELECT COUNT(*) AS c FROM applications WHERE vacancy_id = ? AND status = 'interviewed'",
            (vacancy_id,),
        )
        interviewed = (await cur.fetchone())["c"]
        return {"total": total, "interviewed": interviewed}


async def update_application_status(app_id: int, status: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        await db.execute(
            "UPDATE applications SET status = ? WHERE id = ?",
            (status, app_id),
        )
        await db.commit()


async def delete_application(app_id: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        await db.execute("DELETE FROM applications WHERE id = ?", (app_id,))
        await db.commit()
