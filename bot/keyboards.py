from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)
from bot.config import Settings
from bot.database import GROUP_SCHEDULE

BTN_SCHEDULE = "🗓 Пары 5130901/60005"
BTN_SID = "📊 Оценки СИД"
BTN_OVERDUE = "🚨 Просрочки"
BTN_ADD = "➕ Внешняя задача"
BTN_WHATIF = "🎛 Что если?"
BTN_NOTIFY = "🔔 Уведомления"
BTN_RESET = "🔄 Сброс демо"


def main_reply_kb(settings: Settings) -> ReplyKeyboardMarkup:
    rows: list[list[KeyboardButton]] = []
    if settings.has_https_webapp:
        rows.append(
            [KeyboardButton(text="📱 Открыть Политех.Пульс (Mini App)", web_app=WebAppInfo(url=settings.webapp_url))]
        )
    rows.extend(
        [
            [KeyboardButton(text=BTN_SCHEDULE), KeyboardButton(text=BTN_SID)],
            [KeyboardButton(text=BTN_OVERDUE), KeyboardButton(text=BTN_ADD)],
            [KeyboardButton(text=BTN_WHATIF), KeyboardButton(text=BTN_NOTIFY)],
        ]
    )
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def start_inline_kb(settings: Settings) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if settings.has_https_webapp:
        rows.append(
            [
                InlineKeyboardButton(
                    text="📱 Запустить Единый хаб СДО (Mini App)",
                    web_app=WebAppInfo(url=settings.webapp_url),
                )
            ]
        )
    if settings.has_https_deck:
        rows.append(
            [
                InlineKeyboardButton(
                    text="🖥 Интерактивная презентация проекта",
                    url=settings.deck_url,
                )
            ]
        )
    rows.extend(
        [
            [
                InlineKeyboardButton(text="🗓 Пары сегодня", callback_data="sched:2"),
                InlineKeyboardButton(text="📊 СИД (все dl.*)", callback_data="nav:sid"),
            ],
            [
                InlineKeyboardButton(text="🚨 Просрочки и долги", callback_data="nav:overdue"),
                InlineKeyboardButton(text="🔔 Демо-алерты", callback_data="nav:notify"),
            ],
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def schedule_days_kb(active_wd: int) -> InlineKeyboardMarkup:
    row1 = []
    row2 = []
    for idx, d in enumerate(GROUP_SCHEDULE):
        lbl = f"[{d['short']}]" if d["wd"] == active_wd else d["short"]
        btn = InlineKeyboardButton(text=lbl, callback_data=f"sched:{d['wd']}")
        if idx < 3:
            row1.append(btn)
        else:
            row2.append(btn)
    return InlineKeyboardMarkup(
        inline_keyboard=[
            row1,
            row2,
            [
                InlineKeyboardButton(text="📊 К оценкам СИД", callback_data="nav:sid"),
                InlineKeyboardButton(text="🚨 Просрочки", callback_data="nav:overdue"),
            ],
        ]
    )


def overdue_inline_kb(tasks: list[dict]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for t in tasks[:6]:
        prefix = "✅" if t["is_done"] else "🔴" if t["due_hours"] < 0 else "⬜"
        short_title = t["title"] if len(t["title"]) <= 34 else t["title"][:31] + "..."
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{prefix} {short_title}",
                    callback_data=f"toggle:{t['id']}",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(text="➕ Добавить задачу", callback_data="nav:add"),
            InlineKeyboardButton(text="📊 Проверить СИД", callback_data="nav:sid"),
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def add_course_kb() -> InlineKeyboardMarkup:
    courses = [
        ("alg", "Алгоритмизация (dl.spbstu)"),
        ("phys", "Физика (dl.phmath-spbstu)"),
        ("math", "Высшая математика (dl.phmath)"),
        ("calg", "Компьютерная алгебра (dl.spbstu)"),
        ("org", "Основы рос. гос-ти (dl.hum)"),
        ("eng", "Иностранный язык (dl.hum)"),
    ]
    rows = [[InlineKeyboardButton(text=name, callback_data=f"addc:{code}")] for code, name in courses]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def add_due_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🔴 В просрочки", callback_data="addd:-24:external"),
                InlineKeyboardButton(text="⚡ Через 6 ч", callback_data="addd:6:external"),
            ],
            [
                InlineKeyboardButton(text="⏰ Через 48 ч", callback_data="addd:48:external"),
                InlineKeyboardButton(text="👥 На всю группу (староста)", callback_data="addd:72:crowd"),
            ],
        ]
    )


def notify_demo_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📬 Воскресный дайджест гр. 5130901/60005", callback_data="demo:digest")],
            [InlineKeyboardButton(text="⚡ Алерт «До СИД-теста по Физике 6 часов»", callback_data="demo:6h")],
            [InlineKeyboardButton(text="⚠️ Сигнал «Допуск к экзамену по Алгоритмизации»", callback_data="demo:48h")],
        ]
    )


def whatif_kb(course_code: str, target_score: int) -> InlineKeyboardMarkup:
    low = max(34, target_score - 8)
    high = min(98, target_score + 8)
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="−8 баллов", callback_data=f"wi:{course_code}:{low}"),
                InlineKeyboardButton(text="+8 баллов", callback_data=f"wi:{course_code}:{high}"),
            ],
            [
                InlineKeyboardButton(text="Алгоритмизация", callback_data="wi:alg:68"),
                InlineKeyboardButton(text="Физика", callback_data="wi:phys:78"),
                InlineKeyboardButton(text="Вышмат", callback_data="wi:math:84"),
            ],
        ]
    )
