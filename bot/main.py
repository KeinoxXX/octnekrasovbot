import asyncio
import html
import json
import logging
import sys
from pathlib import Path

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
from bot.database import GROUP_SCHEDULE, PolyTrackDB
from bot.keyboards import (
    BTN_ADD,
    BTN_NOTIFY,
    BTN_OVERDUE,
    BTN_RESET,
    BTN_SCHEDULE,
    BTN_SID,
    BTN_WHATIF,
    add_course_kb,
    add_due_kb,
    main_reply_kb,
    notify_demo_kb,
    overdue_inline_kb,
    schedule_days_kb,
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


def render_schedule_text(wd: int) -> str:
    day = next((d for d in GROUP_SCHEDULE if d["wd"] == wd), GROUP_SCHEDULE[1])
    lines = [
        f"<b>🗓 Расписание гр. 5130901/60005 (ИКНК СПбПУ)</b>",
        f"<i>{day['full']} · Нечётная неделя (РУЗ #45394)</i>",
        "",
    ]
    for time_s, subj, teacher, place, portal in day["lessons"]:
        lines.append(
            f"🕒 <code>{time_s}</code> — <b>{html.escape(subj)}</b>\n"
            f"   └ {html.escape(teacher)} · {html.escape(place)} · <code>{portal}</code>"
        )
    return "\n".join(lines)


def render_sid_text(db: PolyTrackDB, user_id: int) -> str:
    items = db.get_traffic_light(user_id)
    avg_sid = round(sum(i["score"] for i in items) / max(1, len(items)))
    lines = [
        "<b>📊 Единая ведомость СИД со всех порталов СДО</b>",
        f"<i>Гр. 5130901/60005 · dl.spbstu · dl.phmath · dl.hum · lms | Ср. СИД: {avg_sid}/100</i>",
        "",
    ]
    for it in items:
        lines.append(
            f"{it['icon']} <b>{html.escape(it['name'])}</b> — <code>{it['score']}/100</code>\n"
            f"   └ <code>{it['source']}</code> · {it['control_type']} ({it['exam_date']}) · <i>{it['label']}</i>"
        )
    lines.append("\n<i>Откройте «🚨 Просрочки», чтобы закрыть долги и сразу поднять СИД.</i>")
    return "\n".join(lines)


def render_overdue_text(db: PolyTrackDB, user_id: int) -> tuple[str, list[dict]]:
    items = db.get_traffic_light(user_id)
    risks = [
        i for i in items
        if i["overdue"] > 0 or i["score"] < (31 if i["control_type"] == "Экзамен" else 60)
    ]
    tasks = db.get_open_and_recent_tasks(user_id, limit=7)

    lines = [
        "<b>🚨 Просрочки лаб, тестов и риски по экзаменам</b>",
        "<i>Гр. 5130901/60005 · собрано с dl.spbstu, dl.phmath, dl.hum</i>",
        "",
    ]
    if risks:
        lines.append("<b>Риски допуска к зимней сессии:</b>")
        for r in risks:
            lines.append(
                f"{r['icon']} <b>{r['control_type']}: {html.escape(r['name'])}</b> ({r['exam_date']})\n"
                f"   └ СИД <code>{r['score']}/100</code> · просрочено: <b>{r['overdue']}</b> · <code>{r['source']}</code>"
            )
        lines.append("")

    lines.append("<b>Нажмите на работу ниже, чтобы отметить её сданной:</b>")
    for t in tasks[:6]:
        mark = "✅" if t["is_done"] else ("🔴" if t["due_hours"] < 0 else ("🟡" if t["due_hours"] <= 48 else "🟢"))
        due_str = format_due(t["due_hours"], bool(t["is_done"]))
        lines.append(
            f"{mark} <b>{html.escape(t['title'])}</b> (<code>{due_str}</code>)\n"
            f"   └ {html.escape(t['course_name'])} · <code>{t['portal']}</code> · +{t['points']} б."
        )
    return "\n".join(lines), tasks


def render_whatif_text(course_code: str, score: int) -> str:
    names = {
        "alg": "Алгоритмизация и программирование (dl.spbstu.ru)",
        "phys": "Физика (dl.phmath-spbstu.ru)",
        "math": "Высшая математика (dl.phmath-spbstu.ru)",
    }
    cname = names.get(course_code, "Алгоритмизация и программирование")
    filled = round(score / 10)
    bar = "█" * filled + "░" * (10 - filled)

    if score >= 90:
        verdict = "🟢 <b>Автомат «Отлично»</b> — выход на экзамен не требуется."
    elif score >= 85:
        verdict = f"🟢 <b>Автомат «Хорошо»</b> — до «Отлично» остаётся +{90 - score} б."
    elif score >= 60:
        verdict = f"🟢 <b>Уверенный допуск к экзамену</b> — порог 60 б. перекрыт, до автомата не хватает {85 - score} б."
    elif score >= 31:
        verdict = f"🟡 <b>Допуск к экзамену получен</b> (≥ 31 б., на экзамене можно добрать до +30 б.). До 60 б. в семестре не хватает +{60 - score} б."
    else:
        verdict = f"🔴 <b>Недопуск к экзамену</b> — менее 31 б. по СИД (на экзамене можно получить максимум +30 б.). Нужно добрать минимум +{31 - score} б."

    return (
        f"<b>🎛 Калькулятор прогноза СИД «Что если?»</b>\n"
        f"Дисциплина: <b>{cname}</b>\n\n"
        f"Моделируемый СИД: <code>{score} / 100</code>  <code>[{bar}]</code>\n"
        f"Пороги: <code>31 допуск экз.</code> · <code>60 база</code> · <code>85 автомат</code> · <code>90 Отл.</code>\n\n"
        f"{verdict}"
    )


@router.message(CommandStart())
async def cmd_start(message: Message, db: PolyTrackDB, settings: Settings, state: FSMContext) -> None:
    await state.clear()
    user = message.from_user
    full_name = user.full_name if user else "Студент 5130901/60005"
    uid = user.id if user else 0
    db.ensure_user_seeded(uid, full_name)

    items = db.get_traffic_light(uid)
    avg_sid = round(sum(i["score"] for i in items) / max(1, len(items)))
    overdue_total = sum(i["overdue"] for i in items)

    text = (
        f"Привет, <b>{html.escape(full_name)}</b>!\n\n"
        "Это <b>«Политех.Пульс» (PolyTrack)</b> — единый хаб для всех порталов СДО СПбПУ:\n"
        "<code>dl.spbstu.ru</code> · <code>dl.phmath-spbstu.ru</code> · <code>dl.hum-spbstu.ru</code> · <code>lms.spbstu.ru</code>\n\n"
        f"<b>Профиль: ИКНК · гр. 5130901/60005 (07.12–13.12.2026)</b>\n"
        f"📊 Средний СИД: <b>{avg_sid}/100</b>   🚨 Просрочек: <b>{overdue_total}</b>\n\n"
        "Откройте <b>Mini App</b> (внутри вкладки <i>Пары</i>, <i>СИД</i>, <i>Просрочки</i>, <i>Что если?</i>) или используйте кнопки ниже:"
    )
    await message.answer(text, reply_markup=main_reply_kb(settings))
    await message.answer("Быстрые разделы:", reply_markup=start_inline_kb(settings))


@router.message(Command("schedule"))
@router.message(F.text == BTN_SCHEDULE)
async def msg_schedule(message: Message) -> None:
    await message.answer(render_schedule_text(2), reply_markup=schedule_days_kb(2))


@router.callback_query(F.data.startswith("sched:"))
async def cb_schedule(call: CallbackQuery) -> None:
    wd = int(call.data.split(":")[1])
    text = render_schedule_text(wd)
    try:
        await call.message.edit_text(text, reply_markup=schedule_days_kb(wd))
    except Exception:
        await call.message.answer(text, reply_markup=schedule_days_kb(wd))
    await call.answer()


@router.message(Command("sid"))
@router.message(Command("traffic"))
@router.message(F.text == BTN_SID)
async def msg_sid(message: Message, db: PolyTrackDB) -> None:
    uid = message.from_user.id
    db.ensure_user_seeded(uid, message.from_user.full_name)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🚨 Перейти к просрочкам", callback_data="nav:overdue")]]
    )
    await message.answer(render_sid_text(db, uid), reply_markup=kb)


@router.callback_query(F.data == "nav:sid")
async def cb_sid(call: CallbackQuery, db: PolyTrackDB) -> None:
    uid = call.from_user.id
    db.ensure_user_seeded(uid, call.from_user.full_name)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🚨 Перейти к просрочкам", callback_data="nav:overdue")]]
    )
    await call.message.answer(render_sid_text(db, uid), reply_markup=kb)
    await call.answer()


@router.message(Command("overdue"))
@router.message(Command("deadlines"))
@router.message(F.text == BTN_OVERDUE)
async def msg_overdue(message: Message, db: PolyTrackDB) -> None:
    uid = message.from_user.id
    db.ensure_user_seeded(uid, message.from_user.full_name)
    text, tasks = render_overdue_text(db, uid)
    await message.answer(text, reply_markup=overdue_inline_kb(tasks))


@router.callback_query(F.data == "nav:overdue")
async def cb_overdue(call: CallbackQuery, db: PolyTrackDB) -> None:
    uid = call.from_user.id
    db.ensure_user_seeded(uid, call.from_user.full_name)
    text, tasks = render_overdue_text(db, uid)
    await call.message.answer(text, reply_markup=overdue_inline_kb(tasks))
    await call.answer()


@router.callback_query(F.data.startswith("toggle:"))
async def cb_toggle_task(call: CallbackQuery, db: PolyTrackDB) -> None:
    uid = call.from_user.id
    task_id = int(call.data.split(":")[1])
    updated = db.toggle_task(uid, task_id)
    text, tasks = render_overdue_text(db, uid)
    await call.message.edit_text(text, reply_markup=overdue_inline_kb(tasks))
    if updated:
        msg = "Долг закрыт — СИД пересчитан!" if updated["is_done"] else "Возвращено в просрочки."
        await call.answer(msg)
    else:
        await call.answer()


@router.message(Command("add"))
@router.message(F.text == BTN_ADD)
async def msg_add_start(message: Message, state: FSMContext, db: PolyTrackDB) -> None:
    db.ensure_user_seeded(message.from_user.id, message.from_user.full_name)
    await state.set_state(AddTaskFlow.choosing_course)
    await message.answer(
        "<b>Добавление задачи вне Moodle (шаг 1 из 2)</b>\n"
        "Выберите дисциплину группы <code>5130901/60005</code>:",
        reply_markup=add_course_kb(),
    )


@router.callback_query(F.data == "nav:add")
async def cb_add_start(call: CallbackQuery, state: FSMContext, db: PolyTrackDB) -> None:
    db.ensure_user_seeded(call.from_user.id, call.from_user.full_name)
    await state.set_state(AddTaskFlow.choosing_course)
    await call.message.answer(
        "<b>Добавление задачи вне Moodle (шаг 1 из 2)</b>\n"
        "Выберите дисциплину группы <code>5130901/60005</code>:",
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
        "<b>Шаг 2 из 2:</b> отправьте текстом название задания или пересдачи:"
    )
    await call.answer()


@router.message(AddTaskFlow.entering_title, F.text)
async def msg_add_title(message: Message, state: FSMContext) -> None:
    title = message.text.strip()
    if title in {BTN_SCHEDULE, BTN_SID, BTN_OVERDUE, BTN_ADD, BTN_WHATIF, BTN_NOTIFY, BTN_RESET}:
        await state.clear()
        await message.answer("Добавление задачи отменено.")
        return
    await state.update_data(title=title)
    await state.set_state(AddTaskFlow.choosing_due)
    await message.answer(
        f"Задание: <b>{html.escape(title)}</b>\n"
        "Выберите срок сдачи (или опубликуйте на всю группу 5130901/60005):",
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
    mode_lbl = "Краудсорсинг для всей гр. 5130901/60005" if src_type == "crowd" else "Личная внешняя задача"
    await call.message.edit_text(
        f"✅ <b>Сохранено в единый хаб СДО!</b>\n"
        f"• Дисциплина: <b>{html.escape(data['course_name'])}</b>\n"
        f"• Задание: <b>{html.escape(data['title'])}</b>\n"
        f"• Режим: <i>{mode_lbl}</i>"
    )
    await call.answer("Задача добавлена")


@router.message(Command("whatif"))
@router.message(F.text == BTN_WHATIF)
async def msg_whatif(message: Message) -> None:
    await message.answer(render_whatif_text("alg", 68), reply_markup=whatif_kb("alg", 68))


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
        "<b>🔔 Демонстрация умных уведомлений (гр. 5130901/60005)</b>\n"
        "Выберите сценарий, чтобы получить живой пуш-алерт прямо сейчас:",
        reply_markup=notify_demo_kb(),
    )


@router.callback_query(F.data == "nav:notify")
async def cb_notify_menu(call: CallbackQuery) -> None:
    await call.message.answer(
        "<b>🔔 Демонстрация умных уведомлений (гр. 5130901/60005)</b>",
        reply_markup=notify_demo_kb(),
    )
    await call.answer()


@router.callback_query(F.data == "demo:digest")
async def cb_demo_digest(call: CallbackQuery) -> None:
    await call.message.answer(
        "📬 <b>Воскресный дайджест · гр. 5130901/60005 (07.12–13.12)</b>\n\n"
        "🔴 <b>Главный риск недели:</b> Алгоритмизация и программирование (<code>dl.spbstu.ru</code>) — 2 просроченные ЛР до зимнего экзамена.\n\n"
        "<b>Ключевые события (привязано к РУЗ #45394):</b>\n"
        "• Ср, 10:00 (ГЗ 186 А) — <b>Физика</b> (<code>dl.phmath</code>): защита ЛР №1.04 + СИД-тест №2\n"
        "• Чт, 12:00 (3-й корп. 501) — <b>ОРГ</b> (<code>dl.hum</code>): сдача эссе\n"
        "• Пт, 10:00 (3-й корп. 404а) — <b>Алгоритмизация</b> (<code>dl.spbstu</code>): защита ЛР №3–4"
    )
    await call.answer("Дайджест отправлен")


@router.callback_query(F.data == "demo:6h")
async def cb_demo_6h(call: CallbackQuery) -> None:
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🚨 Открыть просрочки и отметить сдачу", callback_data="nav:overdue")]]
    )
    await call.message.answer(
        "⚡ <b>Точечный алерт · До закрытия 6 часов</b>\n\n"
        "Портал: <code>dl.phmath-spbstu.ru</code>\n"
        "Дисциплина: <b>Физика</b> (Андреева Т.А. / Масталиева В.А.)\n"
        "Работа: <b>СИД-тест №2: Законы сохранения и МКТ</b> (<code>+22 б. к СИД</code>)\n\n"
        "После сдачи итоговый СИД вырастет с 54 до 76 — откроется допуск к экзамену 19.01.",
        reply_markup=kb,
    )
    await call.answer("Алерт за 6 ч отправлен")


@router.callback_query(F.data == "demo:48h")
async def cb_demo_48h(call: CallbackQuery) -> None:
    await call.message.answer(
        "⚠️ <b>Контроль допуска к зимнему экзамену</b>\n\n"
        "Портал: <code>dl.spbstu.ru</code> (курс #8059)\n"
        "Дисциплина: <b>Алгоритмизация и программирование</b> (Астахов А.М., 3-й корп. 404а)\n"
        "Осталось сдать ЛР №3 и ЛР №4 до зачётной недели, иначе экзамен 14.01 заблокирован."
    )
    await call.answer("Сигнал допуска отправлен")


@router.message(Command("reset"))
@router.message(F.text == BTN_RESET)
async def msg_reset(message: Message, db: PolyTrackDB, settings: Settings, state: FSMContext) -> None:
    await state.clear()
    db.reset_user(message.from_user.id, message.from_user.full_name)
    await message.answer(
        "🔄 Демо-профиль группы <code>5130901/60005</code> восстановлен (неделя 07.12–13.12.2026).",
        reply_markup=main_reply_kb(settings),
    )


@router.message(F.web_app_data)
async def handle_webapp_data(message: Message, db: PolyTrackDB) -> None:
    try:
        payload = json.loads(message.web_app_data.data)
        if payload.get("action") == "add_task":
            db.add_external_task(
                user_id=message.from_user.id,
                course_code=payload.get("course", "alg"),
                title=payload.get("title", "Новая задача"),
                due_hours=int(payload.get("dueHours", 48)),
                source_type=payload.get("sourceType", "external"),
            )
            await message.answer(
                f"✅ Задача <b>{html.escape(payload.get('title', ''))}</b> синхронизирована из Mini App!"
            )
    except Exception as exc:
        logging.warning("Invalid web_app_data payload: %s", exc)


async def configure_bot_ui(bot: Bot, settings: Settings) -> None:
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Единый хаб СДО (гр. 5130901/60005)"),
            BotCommand(command="schedule", description="Расписание пар 5130901/60005 (РУЗ)"),
            BotCommand(command="sid", description="Сводка оценок СИД со всех dl.*"),
            BotCommand(command="overdue", description="Просрочки лаб, тестов и экзаменов"),
            BotCommand(command="add", description="Добавить внешнюю задачу"),
            BotCommand(command="whatif", description="Калькулятор прогноза СИД"),
            BotCommand(command="notify", description="Тест умных уведомлений"),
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
        logging.error("BOT_TOKEN не задан в .env!")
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
    logging.info("Бот Политех.Пульс запущен: @%s (гр. 5130901/60005, HTTPS Mini App: %s)", me.username, settings.has_https_webapp)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
