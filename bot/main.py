import asyncio
import html
import json
import logging
import sys
from pathlib import Path

# Позволяет запускать как `python -m bot.main`, так и `python bot/main.py`
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    Message,
    WebAppInfo,
)

from bot.config import Settings, load_settings
from bot.database import PolyTrackDB
from bot.keyboards import (
    BTN_ADD,
    BTN_DEADLINES,
    BTN_NOTIFY,
    BTN_RESET,
    BTN_TRAFFIC,
    BTN_WHATIF,
    add_course_kb,
    add_due_kb,
    deadlines_inline_kb,
    main_reply_kb,
    notify_demo_kb,
    start_inline_kb,
    whatif_kb,
)

router = Router()


class AddTaskFlow(StatesGroup):
    choosing_course = State()
    entering_title = State()
    choosing_due = State()


def format_due(due_hours: int, is_done: bool) -> str:
    if is_done:
        return "сдано"
    if due_hours < 0:
        days = max(1, round(abs(due_hours) / 24))
        return f"просрочено {days} дн."
    if due_hours <= 48:
        return f"через {due_hours} ч"
    return f"через {round(due_hours / 24)} дн."


def render_traffic_text(db: PolyTrackDB, user_id: int) -> str:
    items = db.get_traffic_light(user_id)
    ok = sum(1 for i in items if i["status"] == "ok")
    warn = sum(1 for i in items if i["status"] == "warn")
    crit = sum(1 for i in items if i["status"] == "crit")

    lines = [
        "<b>«Светофор» допуска к сессии · СПбПУ</b>",
        f"<i>Осенний семестр · Неделя 11/16 · Норма: {ok} | Внимание: {warn} | Риск: {crit}</i>",
        "",
    ]
    for it in items:
        debt_note = f", долгов: {it['overdue']}" if it["overdue"] else ""
        lines.append(
            f"{it['icon']} <b>{html.escape(it['name'])}</b> — <code>{it['pct']}%</code>\n"
            f"   └ {it['label']} (сдано {it['done']}/{it['total']}{debt_note} · рейтинг {it['score']}/100)"
        )
    lines.append("\n<i>Совет: отметьте горящие задачи в разделе «📅 Дедлайны», чтобы пересчитать статус.</i>")
    return "\n".join(lines)


def render_deadlines_text(db: PolyTrackDB, user_id: int) -> tuple[str, list[dict]]:
    tasks = db.get_open_and_recent_tasks(user_id, limit=7)
    lines = [
        "<b>Единая лента дедлайнов (Moodle + внешние задачи)</b>",
        "<i>Нажмите на задание ниже, чтобы отметить его сданным и сразу обновить «Светофор»:</i>",
        "",
    ]
    for t in tasks:
        mark = "✅" if t["is_done"] else ("🔴" if t["due_hours"] < 0 else ("🟡" if t["due_hours"] <= 48 else "🟢"))
        src = (
            "краудсорсинг старост"
            if t["source_type"] == "crowd"
            else ("чат / устно" if t["source_type"] == "external" else "dl.spbstu.ru")
        )
        due_str = format_due(t["due_hours"], bool(t["is_done"]))
        lines.append(
            f"{mark} <b>{html.escape(t['title'])}</b> (<code>{due_str}</code>)\n"
            f"   └ {html.escape(t['course_name'])} · +{t['points']} б. · <i>{src}</i>"
        )
    return "\n".join(lines), tasks


def render_whatif_text(course_code: str, score: int) -> str:
    names = {
        "db": "Базы данных",
        "alg": "Алгоритмы и структуры данных",
        "phys": "Общая физика: Электромагнетизм",
    }
    cname = names.get(course_code, "Базы данных")
    filled = round(score / 10)
    bar = "█" * filled + "░" * (10 - filled)

    if score >= 90:
        verdict = "🟢 <b>Автомат «Отлично»</b> — выход на экзамен не требуется."
    elif score >= 80:
        verdict = f"🟢 <b>Автомат «Хорошо»</b> — до «Отлично» остаётся +{90 - score} б."
    elif score >= 60:
        verdict = f"🟡 <b>Допуск к экзамену получен</b> — до автомата не хватает {80 - score} б."
    else:
        verdict = f"🔴 <b>Риск недопуска</b> — ниже порога 60 б. (нужно добрать минимум +{60 - score} б.)."

    return (
        f"<b>Калькулятор прогноза «Что если?»</b>\n"
        f"Дисциплина: <b>{cname}</b>\n\n"
        f"Моделируемый итог: <code>{score} / 100</code>  <code>[{bar}]</code>\n"
        f"Пороги кафедры: <code>60 допуск</code> · <code>80 автомат Хор.</code> · <code>90 Отл.</code>\n\n"
        f"{verdict}"
    )


@router.message(CommandStart())
async def cmd_start(message: Message, db: PolyTrackDB, settings: Settings, state: FSMContext) -> None:
    await state.clear()
    user = message.from_user
    full_name = user.full_name if user else "Студент СПбПУ"
    uid = user.id if user else 0
    db.ensure_user_seeded(uid, full_name)

    items = db.get_traffic_light(uid)
    ok = sum(1 for i in items if i["status"] == "ok")
    warn = sum(1 for i in items if i["status"] == "warn")
    crit = sum(1 for i in items if i["status"] == "crit")

    text = (
        f"Привет, <b>{html.escape(full_name)}</b>!\n\n"
        "Это <b>«Политех.Пульс» (PolyTrack)</b> — интеллектуальный агрегатор учебных дедлайнов "
        "и трекер допуска к сессии поверх СДО СПбПУ (<code>dl.spbstu.ru</code>).\n\n"
        f"<b>Ваш демо-профиль (ИКНК · Неделя 11/16):</b>\n"
        f"🟢 По графику: <b>{ok}</b>   🟡 Внимание: <b>{warn}</b>   🔴 Риск недопуска: <b>{crit}</b>\n\n"
        "Выберите действие в меню ниже или откройте интерактивный <b>Telegram Mini App</b>:"
    )
    await message.answer(text, reply_markup=main_reply_kb(settings))
    await message.answer("Быстрые разделы сервиса:", reply_markup=start_inline_kb(settings))


@router.message(Command("traffic"))
@router.message(F.text == BTN_TRAFFIC)
async def msg_traffic(message: Message, db: PolyTrackDB) -> None:
    uid = message.from_user.id
    db.ensure_user_seeded(uid, message.from_user.full_name)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="📅 Перейти к горящим задачам", callback_data="nav:deadlines")]]
    )
    await message.answer(render_traffic_text(db, uid), reply_markup=kb)


@router.callback_query(F.data == "nav:traffic")
async def cb_traffic(call: CallbackQuery, db: PolyTrackDB) -> None:
    uid = call.from_user.id
    db.ensure_user_seeded(uid, call.from_user.full_name)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="📅 Перейти к горящим задачам", callback_data="nav:deadlines")]]
    )
    await call.message.answer(render_traffic_text(db, uid), reply_markup=kb)
    await call.answer()


@router.message(Command("deadlines"))
@router.message(F.text == BTN_DEADLINES)
async def msg_deadlines(message: Message, db: PolyTrackDB) -> None:
    uid = message.from_user.id
    db.ensure_user_seeded(uid, message.from_user.full_name)
    text, tasks = render_deadlines_text(db, uid)
    await message.answer(text, reply_markup=deadlines_inline_kb(tasks))


@router.callback_query(F.data == "nav:deadlines")
async def cb_deadlines(call: CallbackQuery, db: PolyTrackDB) -> None:
    uid = call.from_user.id
    db.ensure_user_seeded(uid, call.from_user.full_name)
    text, tasks = render_deadlines_text(db, uid)
    await call.message.answer(text, reply_markup=deadlines_inline_kb(tasks))
    await call.answer()


@router.callback_query(F.data.startswith("toggle:"))
async def cb_toggle_task(call: CallbackQuery, db: PolyTrackDB) -> None:
    uid = call.from_user.id
    task_id = int(call.data.split(":")[1])
    updated = db.toggle_task(uid, task_id)
    text, tasks = render_deadlines_text(db, uid)
    await call.message.edit_text(text, reply_markup=deadlines_inline_kb(tasks))
    if updated:
        msg = "Отмечено сданным! Светофор обновлён." if updated["is_done"] else "Возвращено в список открытых задач."
        await call.answer(msg)
    else:
        await call.answer()


@router.message(Command("add"))
@router.message(F.text == BTN_ADD)
async def msg_add_start(message: Message, state: FSMContext, db: PolyTrackDB) -> None:
    db.ensure_user_seeded(message.from_user.id, message.from_user.full_name)
    await state.set_state(AddTaskFlow.choosing_course)
    await message.answer(
        "<b>Добавление «внешней» задачи (шаг 1 из 2)</b>\n"
        "Выберите дисциплину, по которой преподаватель выдал задание устно или в чате группы:",
        reply_markup=add_course_kb(),
    )


@router.callback_query(F.data == "nav:add")
async def cb_add_start(call: CallbackQuery, state: FSMContext, db: PolyTrackDB) -> None:
    db.ensure_user_seeded(call.from_user.id, call.from_user.full_name)
    await state.set_state(AddTaskFlow.choosing_course)
    await call.message.answer(
        "<b>Добавление «внешней» задачи (шаг 1 из 2)</b>\n"
        "Выберите дисциплину, по которой преподаватель выдал задание устно или в чате группы:",
        reply_markup=add_course_kb(),
    )
    await call.answer()


@router.callback_query(AddTaskFlow.choosing_course, F.data.startswith("addc:"))
async def cb_add_course(call: CallbackQuery, state: FSMContext, db: PolyTrackDB) -> None:
    code = call.data.split(":")[1]
    cname = db.get_course_name(call.from_user.id, code)
    await state.update_data(course_code=code, course_name=cname)
    await state.set_state(AddTaskFlow.entering_title)
    await call.message.edit_text(
        f"Дисциплина: <b>{html.escape(cname)}</b>\n\n"
        "<b>Шаг 2 из 2:</b> отправьте текстом название задания (например: <i>Принести протокол измерений ЛР №5</i>):"
    )
    await call.answer()


@router.message(AddTaskFlow.entering_title, F.text)
async def msg_add_title(message: Message, state: FSMContext) -> None:
    title = message.text.strip()
    if title in {BTN_TRAFFIC, BTN_DEADLINES, BTN_ADD, BTN_WHATIF, BTN_NOTIFY, BTN_RESET}:
        await state.clear()
        await message.answer("Добавление задачи отменено.")
        return
    await state.update_data(title=title)
    await state.set_state(AddTaskFlow.choosing_due)
    await message.answer(
        f"Задание: <b>{html.escape(title)}</b>\n"
        "Укажите срок сдачи (или опубликуйте дедлайн как староста для всей группы):",
        reply_markup=add_due_kb(),
    )


@router.callback_query(AddTaskFlow.choosing_due, F.data.startswith("addd:"))
async def cb_add_finish(call: CallbackQuery, state: FSMContext, db: PolyTrackDB) -> None:
    _, hours_s, src_type = call.data.split(":")
    data = await state.get_data()
    await state.clear()

    uid = call.from_user.id
    db.add_external_task(
        user_id=uid,
        course_code=data["course_code"],
        title=data["title"],
        due_hours=int(hours_s),
        source_type=src_type,
    )
    mode_lbl = "Групповой дедлайн (краудсорсинг старост)" if src_type == "crowd" else "Личная внешняя задача"
    await call.message.edit_text(
        f"✅ <b>Сохранено в «Политех.Пульс»!</b>\n"
        f"• Дисциплина: <b>{html.escape(data['course_name'])}</b>\n"
        f"• Задание: <b>{html.escape(data['title'])}</b>\n"
        f"• Режим: <i>{mode_lbl}</i>\n\n"
        "Бот автоматически поставил напоминания за 48 ч и за 6 ч до срока."
    )
    await call.answer("Задача добавлена")


@router.message(Command("whatif"))
@router.message(F.text == BTN_WHATIF)
async def msg_whatif(message: Message) -> None:
    await message.answer(render_whatif_text("db", 82), reply_markup=whatif_kb("db", 82))


@router.callback_query(F.data.startswith("wi:"))
async def cb_whatif(call: CallbackQuery) -> None:
    _, code, score_s = call.data.split(":")
    score = int(score_s)
    text = render_whatif_text(code, score)
    try:
        await call.message.edit_text(text, reply_markup=whatif_kb(code, score))
    except Exception:
        await call.message.answer(text, reply_markup=whatif_kb(code, score))
    await call.answer()


@router.message(Command("notify"))
@router.message(F.text == BTN_NOTIFY)
async def msg_notify_menu(message: Message) -> None:
    await message.answer(
        "<b>Демонстрация умных уведомлений «Политех.Пульс»</b>\n"
        "Фильтр анти-спама отправляет только реальные риски и еженедельную сводку. "
        "Нажмите кнопку ниже, чтобы получить живой пример уведомления прямо сейчас:",
        reply_markup=notify_demo_kb(),
    )


@router.callback_query(F.data == "nav:notify")
async def cb_notify_menu(call: CallbackQuery) -> None:
    await call.message.answer(
        "<b>Демонстрация умных уведомлений «Политех.Пульс»</b>\n"
        "Нажмите кнопку ниже, чтобы протестировать реальный пуш-алерт бота:",
        reply_markup=notify_demo_kb(),
    )
    await call.answer()


@router.callback_query(F.data == "demo:digest")
async def cb_demo_digest(call: CallbackQuery, db: PolyTrackDB) -> None:
    uid = call.from_user.id
    db.ensure_user_seeded(uid, call.from_user.full_name)
    items = db.get_traffic_light(uid)
    crit_names = [i["name"] for i in items if i["status"] == "crit"]
    focus_line = (
        f"🔴 Приоритет недели: <b>{html.escape(', '.join(crit_names))}</b> (требуется закрыть долги для допуска)."
        if crit_names
        else "🟢 Критических рисков недопуска на этой неделе нет!"
    )
    await call.message.answer(
        "📬 <b>Воскресный дайджест · Неделя 12 семестра</b>\n\n"
        f"{focus_line}\n\n"
        "<b>План ближайших сдач (привязано к РУЗ СПбПУ):</b>\n"
        "• Пн, 10:00 (ГЗ, ауд. 230) — <b>Базы данных</b>: ЛР №4 (осталось 6 ч)\n"
        "• Ср, 14:00 (ФизМех) — <b>Общая физика</b>: Рубежный тест №2 (через 48 ч)\n"
        "• Пт, 12:00 (ИКНК) — <b>Алгоритмы</b>: ЛР №4 (КМП)\n\n"
        "<i>Сданные работы автоматически исключены из напоминаний.</i>"
    )
    await call.answer("Воскресный дайджест отправлен")


@router.callback_query(F.data == "demo:6h")
async def cb_demo_6h(call: CallbackQuery) -> None:
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="📅 Открыть ленту и отметить сдачу", callback_data="nav:deadlines")]]
    )
    await call.message.answer(
        "⚡ <b>Точечное напоминание · До закрытия 6 часов</b>\n\n"
        "Дисциплина: <b>Базы данных</b> (СДО ИКНК)\n"
        "Задание: <b>ЛР №4: Нормализация до 3НФ и BCNF</b> (<code>+18 баллов</code>)\n\n"
        "Если не загрузить отчёт до 23:59, статус предмета перейдёт из 🟡 в 🔴 зону риска.",
        reply_markup=kb,
    )
    await call.answer("Алерт за 6 ч отправлен")


@router.callback_query(F.data == "demo:48h")
async def cb_demo_48h(call: CallbackQuery) -> None:
    await call.message.answer(
        "⚠️ <b>Рубежный контроль через 48 часов</b>\n\n"
        "Дисциплина: <b>Общая физика: Электромагнетизм</b>\n"
        "Событие: <b>Рубежный тест №2: Уравнения Максвелла</b> (<code>+20 баллов</code>)\n"
        "Пара в РУЗ: Среда, 14:00 · Главный учебный корпус.\n\n"
        "<i>Вес теста составляет 24% от рейтинга допуска к экзамену.</i>"
    )
    await call.answer("Рубежный сигнал отправлен")


@router.message(Command("reset"))
@router.message(F.text == BTN_RESET)
async def msg_reset(message: Message, db: PolyTrackDB, settings: Settings, state: FSMContext) -> None:
    await state.clear()
    db.reset_user(message.from_user.id, message.from_user.full_name)
    await message.answer(
        "🔄 Демо-профиль студента СПбПУ восстановлен к исходному состоянию 11-й недели семестра.",
        reply_markup=main_reply_kb(settings),
    )


@router.message(F.web_app_data)
async def handle_webapp_data(message: Message, db: PolyTrackDB) -> None:
    """Обработка данных, отправленных напрямую из Telegram Mini App (app.html)."""
    try:
        payload = json.loads(message.web_app_data.data)
        if payload.get("action") == "add_task":
            db.add_external_task(
                user_id=message.from_user.id,
                course_code=payload.get("course", "db"),
                title=payload.get("title", "Новая задача"),
                due_hours=int(payload.get("dueHours", 48)),
                source_type=payload.get("sourceType", "external"),
            )
            await message.answer(
                f"✅ Задача <b>{html.escape(payload.get('title', ''))}</b> синхронизирована из Mini App с базой бота!"
            )
    except Exception as exc:
        logging.warning("Invalid web_app_data payload: %s", exc)


async def configure_bot_ui(bot: Bot, settings: Settings) -> None:
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Открыть дашборд Политех.Пульс"),
            BotCommand(command="traffic", description="Светофор допуска по дисциплинам"),
            BotCommand(command="deadlines", description="Горящие дедлайны и отметка сдачи"),
            BotCommand(command="add", description="Добавить внешнюю задачу (чат/пара)"),
            BotCommand(command="whatif", description="Калькулятор прогноза балла"),
            BotCommand(command="notify", description="Тест умных уведомлений (дайджест / 6ч)"),
            BotCommand(command="reset", description="Сбросить демо-профиль"),
        ]
    )
    if settings.has_https_webapp:
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(
                text="Пульс",
                web_app=WebAppInfo(url=settings.webapp_url),
            )
        )


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(name)s: %(message)s",
    )
    settings = load_settings()
    if not settings.bot_token or "your_botfather_token" in settings.bot_token:
        logging.error(
            "BOT_TOKEN не задан! Создайте файл .env на основе .env.example и вставьте токен от @BotFather."
        )
        sys.exit(1)

    db = PolyTrackDB(settings.db_path)
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp["db"] = db
    dp["settings"] = settings
    dp.include_router(router)

    me = await bot.get_me()
    await configure_bot_ui(bot, settings)
    logging.info("Бот Политех.Пульс запущен: @%s (HTTPS Mini App: %s)", me.username, settings.has_https_webapp)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
