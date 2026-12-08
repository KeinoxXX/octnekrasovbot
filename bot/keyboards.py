from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)
from bot.config import Settings

BTN_TRAFFIC = "🚦 Светофор"
BTN_DEADLINES = "📅 Дедлайны"
BTN_ADD = "➕ Внешняя задача"
BTN_WHATIF = "🎛 Что если?"
BTN_NOTIFY = "🔔 Демо-уведомления"
BTN_RESET = "🔄 Сброс демо"


def main_reply_kb(settings: Settings) -> ReplyKeyboardMarkup:
    rows: list[list[KeyboardButton]] = []
    if settings.has_https_webapp:
        rows.append(
            [KeyboardButton(text="📱 Открыть Политех.Пульс (Mini App)", web_app=WebAppInfo(url=settings.webapp_url))]
        )
    rows.extend(
        [
            [KeyboardButton(text=BTN_TRAFFIC), KeyboardButton(text=BTN_DEADLINES)],
            [KeyboardButton(text=BTN_ADD), KeyboardButton(text=BTN_WHATIF)],
            [KeyboardButton(text=BTN_NOTIFY), KeyboardButton(text=BTN_RESET)],
        ]
    )
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def start_inline_kb(settings: Settings) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if settings.has_https_webapp:
        rows.append(
            [
                InlineKeyboardButton(
                    text="📱 Запустить Политех.Пульс (Mini App)",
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
                InlineKeyboardButton(text="🚦 Мой светофор", callback_data="nav:traffic"),
                InlineKeyboardButton(text="📅 Горящие задачи", callback_data="nav:deadlines"),
            ],
            [
                InlineKeyboardButton(text="🔔 Тест умных алертов", callback_data="nav:notify"),
                InlineKeyboardButton(text="🎛 Прогноз балла", callback_data="wi:db:82"),
            ],
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def deadlines_inline_kb(tasks: list[dict]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for t in tasks[:6]:
        prefix = "✅" if t["is_done"] else "⬜"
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
            InlineKeyboardButton(text="🚦 К светофору", callback_data="nav:traffic"),
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def add_course_kb() -> InlineKeyboardMarkup:
    courses = [
        ("db", "Базы данных"),
        ("alg", "Алгоритмы и структуры данных"),
        ("phys", "Общая физика"),
        ("math", "Математический анализ"),
        ("hist", "История России"),
    ]
    rows = [[InlineKeyboardButton(text=name, callback_data=f"addc:{code}")] for code, name in courses]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def add_due_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⚡ Через 6 ч (срочно)", callback_data="addd:6:external"),
                InlineKeyboardButton(text="⏰ Через 48 ч", callback_data="addd:48:external"),
            ],
            [
                InlineKeyboardButton(text="📆 Через 5 дней", callback_data="addd:120:external"),
                InlineKeyboardButton(text="👥 Дедлайн на группу (староста)", callback_data="addd:72:crowd"),
            ],
        ]
    )


def notify_demo_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📬 Прислать воскресный дайджест", callback_data="demo:digest")],
            [InlineKeyboardButton(text="⚡ Прислать алерт «До дедлайна 6 часов»", callback_data="demo:6h")],
            [InlineKeyboardButton(text="⚠️ Прислать рубежный сигнал (48 часов)", callback_data="demo:48h")],
        ]
    )


def whatif_kb(course_code: str, target_score: int) -> InlineKeyboardMarkup:
    low = max(40, target_score - 8)
    high = min(98, target_score + 8)
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="−8 баллов", callback_data=f"wi:{course_code}:{low}"),
                InlineKeyboardButton(text="+8 баллов", callback_data=f"wi:{course_code}:{high}"),
            ],
            [
                InlineKeyboardButton(text="Базы данных", callback_data="wi:db:82"),
                InlineKeyboardButton(text="Алгоритмы", callback_data="wi:alg:64"),
                InlineKeyboardButton(text="Физика", callback_data="wi:phys:76"),
            ],
        ]
    )
