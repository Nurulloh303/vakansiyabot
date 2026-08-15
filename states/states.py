from aiogram.fsm.state import State, StatesGroup


class ApplyFlow(StatesGroup):
    full_name = State()
    age = State()
    phone = State()
    region = State()
    district = State()
    vacancy = State()
    experience = State()
    prev_workplace = State()
    work_days = State()
    work_time = State()
    achievements = State()
    video_note = State()
    confirm = State()


class AdminAddVacancy(StatesGroup):
    title = State()
    description = State()


class AdminSearch(StatesGroup):
    phone = State()
