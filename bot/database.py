from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Any, Iterator

PROFILE_VERSION = 2  # Автоматическое обновление демо-профиля на гр. 5130901/60005 (07.12–13.12.2026)

# Реальное расписание гр. 5130901/60005 (РУЗ СПбПУ #45394, нечётная неделя 07.12–13.12.2026)
GROUP_SCHEDULE = [
    {
        "wd": 1,
        "short": "Пн 07.12",
        "full": "Понедельник, 7 декабря",
        "lessons": [
            ("12:00–13:40", "Компьютерная алгебра [Лаб]", "Малышев И.А.", "3-й корп., 405", "dl.spbstu.ru"),
            ("14:00–15:40", "Алгоритмизация и программирование [Лек]", "Хлопин С.В.", "ГЗ, 237", "dl.spbstu.ru"),
            ("16:00–17:40", "Высшая математика [Пр]", "Солева Н.Ю.", "ГЗ, 107", "dl.phmath-spbstu.ru"),
        ],
    },
    {
        "wd": 2,
        "short": "Вт 08.12 •",
        "full": "Вторник, 8 декабря (Сегодня)",
        "lessons": [
            ("10:00–11:40", "Элективная физическая культура [Пр]", "Кафедра ФКиС", "Спорткомплекс", "dl.spbstu.ru"),
            ("12:00–13:40", "Введение в проф. деятельность [Лек]", "Новопашенный А.Г.", "3-й корп., 201", "dl.spbstu.ru"),
            ("14:00–15:40", "Физика [Пр]", "Масталиева В.А.", "3-й корп., 205", "dl.phmath-spbstu.ru"),
        ],
    },
    {
        "wd": 3,
        "short": "Ср 09.12",
        "full": "Среда, 9 декабря",
        "lessons": [
            ("10:00–11:40", "Физика [Лаб]", "Гасумянц В.Э. / Фараджева М.П.", "ГЗ, 186 А", "dl.phmath-spbstu.ru"),
            ("12:00–13:40", "Физика [Лек]", "Андреева Т.А.", "ГЗ, 237", "dl.phmath-spbstu.ru"),
            ("14:00–15:40", "Высшая математика [Пр]", "Солева Н.Ю.", "ГЗ, 107", "dl.phmath-spbstu.ru"),
            ("16:00–17:40", "Основы цифровых технологий [Пр]", "Косторнова А.С.", "3-й корп., 404а", "dl.spbstu.ru"),
        ],
    },
    {
        "wd": 4,
        "short": "Чт 10.12",
        "full": "Четверг, 10 декабря",
        "lessons": [
            ("10:00–11:40", "Иностранный язык: Базовый курс [Пр]", "Божик С.Л.", "11-й корп., 309", "dl.hum-spbstu.ru"),
            ("12:00–13:40", "Основы рос. государственности [Пр]", "Николаенко Г.А.", "3-й корп., 501", "dl.hum-spbstu.ru"),
            ("16:00–17:40", "Компьютерная алгебра [Лек]", "Малышев И.А.", "3-й корп., 215", "dl.spbstu.ru"),
            ("18:00–19:40", "Факультатив по математике [Пр]", "Грищенко А.А.", "3-й корп., 201", "dl.phmath-spbstu.ru"),
        ],
    },
    {
        "wd": 5,
        "short": "Пт 11.12",
        "full": "Пятница, 11 декабря",
        "lessons": [
            ("10:00–11:40", "Алгоритмизация и программирование [Лаб]", "Астахов А.М.", "3-й корп., 404а", "dl.spbstu.ru"),
            ("14:00–15:40", "Высшая математика [Лек]", "Кондратьева Н.В.", "3-й корп., 201", "dl.phmath-spbstu.ru"),
            ("18:00–19:40", "Факультатив по физике [Пр]", "ФизМех СПбПУ", "ГЗ, 237", "dl.phmath-spbstu.ru"),
        ],
    },
    {
        "wd": 6,
        "short": "Сб 12.12",
        "full": "Суббота, 12 декабря",
        "lessons": [
            ("16:00–17:40", "Консультация по закрытию ЛР и СИД", "Кафедры ИКНК", "Онлайн · dl.spbstu.ru", "lms.spbstu.ru"),
        ],
    },
]

# Реальные дисциплины группы 5130901/60005 со всех порталов СДО
SEED_COURSES = [
    # (code, name, portal, control_type, exam_date, base_earned, sid_breakdown)
    ("alg", "Алгоритмизация и программирование", "dl.spbstu.ru", "Экзамен", "14.01.2027", 18, "ЛР 1–2: 18/20 · Тест №1: 12/15"),
    ("phys", "Физика", "dl.phmath-spbstu.ru", "Экзамен", "19.01.2027", 22, "СИД Механика: 18/20 · ЛР 1.01–1.03: 20/25"),
    ("math", "Высшая математика", "dl.phmath-spbstu.ru", "Экзамен", "23.01.2027", 24, "ИДЗ №1: 18/20 · КТ №1: 19/20"),
    ("calg", "Компьютерная алгебра", "dl.spbstu.ru", "Диф. зачёт", "25.12.2026", 26, "ЛР 1–3 (405): 38/40 · Тест СИД: 20/20"),
    ("oct", "Основы цифровых технологий", "dl.spbstu.ru", "Зачёт", "23.12.2026", 28, "Практики 1–4: 40/45 · Проект: 18/20"),
    ("org", "Основы рос. государственности", "dl.hum-spbstu.ru", "Зачёт", "24.12.2026", 24, "Семинары: 32/35 · Тест dl.hum: 22/25"),
    ("eng", "Иностранный язык: Базовый курс", "dl.hum-spbstu.ru", "Зачёт", "24.12.2026", 28, "Unit 1–4 (lms.spbstu): 38/40"),
    ("vpd", "Введение в проф. деятельность", "dl.spbstu.ru", "Зачёт", "22.12.2026", 30, "Тест ИКНК: 26/30 · Отчёт: 30/30"),
]

SEED_TASKS = [
    # (course_code, title, kind, points, due_hours, is_done, source_type)
    ("alg", "ЛР №1–2: Указатели и динамические массивы", "Лабораторная", 16, -240, 1, "moodle"),
    ("alg", "ЛР №3: Рекурсия и быстрая сортировка", "Лабораторная", 16, -72, 0, "moodle"),
    ("alg", "ЛР №4: Связные списки и стек (404а)", "Лабораторная", 18, -24, 0, "moodle"),
    ("alg", "Итоговый тест СИД: Алгоритмы поиска", "Тест СИД", 16, 36, 0, "moodle"),
    ("alg", "Допуск к зимнему экзамену (минимум 4 ЛР)", "Экзамен", 16, 168, 0, "moodle"),

    ("phys", "Отчёт ЛР №1.01–1.02 (ГЗ 186 А)", "Лабораторная", 18, -300, 1, "moodle"),
    ("phys", "Защита ЛР №1.04: Маятник Обербека", "Лабораторная", 16, -48, 0, "moodle"),
    ("phys", "СИД-тест №2: Законы сохранения и МКТ", "Тест СИД", 22, 6, 0, "moodle"),
    ("phys", "Коллоквиум по динамике (из чата)", "Коллоквиум", 22, 48, 1, "external"),

    ("math", "ИДЗ №1: Пределы и непрерывность", "ИДЗ", 18, -420, 1, "moodle"),
    ("math", "Контрольная точка №1: Дифференцирование", "Контрольная", 20, -200, 1, "moodle"),
    ("math", "СИД-тест: Матрицы и линейная алгебра", "Тест СИД", 18, -36, 0, "moodle"),
    ("math", "Типовой расчёт №2: Интегралы", "Типовой расчёт", 20, 48, 0, "moodle"),

    ("calg", "ЛР №1–2: Символьные вычисления", "Лабораторная", 20, -360, 1, "moodle"),
    ("calg", "ЛР №3: Алгоритм Евклида", "Лабораторная", 20, -140, 1, "moodle"),
    ("calg", "СИД-тест модуля 1–2 (dl.spbstu.ru)", "Тест СИД", 18, -40, 1, "moodle"),
    ("calg", "Финальная ЛР №4: Полиномиальные системы", "Лабораторная", 16, 144, 0, "moodle"),

    ("oct", "Практические работы №1–3 (404а)", "Практика", 24, -300, 1, "moodle"),
    ("oct", "Тест СИД: Цифровые сервисы", "Тест СИД", 24, -96, 1, "moodle"),
    ("oct", "Защита проекта «Политех.Пульс»", "Проект", 24, 24, 1, "external"),

    ("org", "Онлайн-тест модулей 1–3 (dl.hum)", "Тест СИД", 24, -220, 1, "moodle"),
    ("org", "Аналитическое эссе (срок от старосты)", "Эссе", 26, -20, 0, "crowd"),
    ("org", "Зачётный семинар (3-й корп., 501)", "Зачёт", 26, 96, 1, "moodle"),

    ("eng", "Unit 1–3 Tests (lms.spbstu.ru)", "Тест СИД", 26, -280, 1, "moodle"),
    ("eng", "Презентация по специальности (11-й, 309)", "Практика", 24, -80, 1, "moodle"),
    ("eng", "Итоговый тест СИД (Unit 4)", "Тест СИД", 22, 72, 1, "moodle"),

    ("vpd", "Вводный тест ИКНК (dl.spbstu.ru)", "Тест СИД", 35, -260, 1, "moodle"),
    ("vpd", "Отчёт по профориентационному модулю", "Отчёт", 35, -100, 1, "moodle"),
]


class PolyTrackDB:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    profile_version INTEGER NOT NULL DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS user_courses (
                    user_id INTEGER NOT NULL,
                    code TEXT NOT NULL,
                    name TEXT NOT NULL,
                    source TEXT NOT NULL,
                    control_type TEXT NOT NULL DEFAULT 'Экзамен',
                    exam_date TEXT NOT NULL DEFAULT '',
                    base_earned INTEGER NOT NULL,
                    sid_breakdown TEXT NOT NULL DEFAULT '',
                    PRIMARY KEY (user_id, code)
                );

                CREATE TABLE IF NOT EXISTS user_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    course_code TEXT NOT NULL,
                    title TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    points INTEGER NOT NULL,
                    due_hours INTEGER NOT NULL,
                    is_done INTEGER NOT NULL DEFAULT 0,
                    source_type TEXT NOT NULL DEFAULT 'moodle'
                );
                """
            )
            # Мягкая миграция старой БД v1 -> v2 (добавление новых колонок при необходимости)
            u_cols = {r["name"] for r in conn.execute("PRAGMA table_info(users)").fetchall()}
            if "profile_version" not in u_cols:
                conn.execute("ALTER TABLE users ADD COLUMN profile_version INTEGER NOT NULL DEFAULT 1")
            c_cols = {r["name"] for r in conn.execute("PRAGMA table_info(user_courses)").fetchall()}
            if "control_type" not in c_cols:
                conn.execute("ALTER TABLE user_courses ADD COLUMN control_type TEXT NOT NULL DEFAULT 'Экзамен'")
            if "exam_date" not in c_cols:
                conn.execute("ALTER TABLE user_courses ADD COLUMN exam_date TEXT NOT NULL DEFAULT ''")
            if "sid_breakdown" not in c_cols:
                conn.execute("ALTER TABLE user_courses ADD COLUMN sid_breakdown TEXT NOT NULL DEFAULT ''")

    def ensure_user_seeded(self, user_id: int, full_name: str) -> None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT user_id, profile_version FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            if row and row["profile_version"] >= PROFILE_VERSION:
                return
            conn.execute("DELETE FROM user_tasks WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM user_courses WHERE user_id = ?", (user_id,))
            conn.execute(
                "INSERT OR REPLACE INTO users (user_id, full_name, profile_version) VALUES (?, ?, ?)",
                (user_id, full_name, PROFILE_VERSION),
            )
            self._seed_for_user(conn, user_id)

    def reset_user(self, user_id: int, full_name: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM user_tasks WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM user_courses WHERE user_id = ?", (user_id,))
            conn.execute(
                "INSERT OR REPLACE INTO users (user_id, full_name, profile_version) VALUES (?, ?, ?)",
                (user_id, full_name, PROFILE_VERSION),
            )
            self._seed_for_user(conn, user_id)

    def _seed_for_user(self, conn: sqlite3.Connection, user_id: int) -> None:
        conn.executemany(
            """
            INSERT INTO user_courses (user_id, code, name, source, control_type, exam_date, base_earned, sid_breakdown)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [(user_id, c[0], c[1], c[2], c[3], c[4], c[5], c[6]) for c in SEED_COURSES],
        )
        conn.executemany(
            """
            INSERT INTO user_tasks (user_id, course_code, title, kind, points, due_hours, is_done, source_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [(user_id, t[0], t[1], t[2], t[3], t[4], t[5], t[6]) for t in SEED_TASKS],
        )

    def get_traffic_light(self, user_id: int) -> list[dict[str, Any]]:
        with self._connect() as conn:
            courses = conn.execute(
                """
                SELECT code, name, source, control_type, exam_date, base_earned, sid_breakdown
                FROM user_courses WHERE user_id = ?
                """,
                (user_id,),
            ).fetchall()
            tasks = conn.execute(
                "SELECT * FROM user_tasks WHERE user_id = ? ORDER BY due_hours ASC",
                (user_id,),
            ).fetchall()

        by_course: dict[str, list[sqlite3.Row]] = {c["code"]: [] for c in courses}
        for t in tasks:
            by_course.setdefault(t["course_code"], []).append(t)

        results: list[dict[str, Any]] = []
        for c in courses:
            ctasks = by_course.get(c["code"], [])
            total = len(ctasks)
            done = sum(1 for t in ctasks if t["is_done"])
            overdue = sum(1 for t in ctasks if not t["is_done"] and t["due_hours"] < 0)
            urgent = sum(1 for t in ctasks if not t["is_done"] and 0 <= t["due_hours"] <= 48)

            max_pts = sum(t["points"] for t in ctasks)
            earned_pts = sum(t["points"] for t in ctasks if t["is_done"])
            sid_score = min(100, round(((c["base_earned"] + earned_pts) / max(1, c["base_earned"] + max_pts)) * 100))
            pct = round((done / total) * 100) if total else 100

            is_exam = c["control_type"] == "Экзамен"
            pass_min = 31 if is_exam else 60
            if sid_score < pass_min or overdue >= 2 or pct < 50:
                status = "crit"
                icon = "🔴"
                label = "Недопуск (< 31 б.)" if (is_exam and sid_score < 31) else "Риск недопуска"
            elif overdue == 1 or (is_exam and sid_score < 60) or urgent > 0 or pct < 80:
                status = "warn"
                icon = "🟡"
                label = "Есть просрочка" if overdue == 1 else ("Допуск к экз." if is_exam and sid_score < 60 else "Близкий рубеж")
            else:
                status = "ok"
                icon = "🟢"
                label = "Автомат" if sid_score >= 85 else "Допуск по графику"

            results.append(
                {
                    "code": c["code"],
                    "name": c["name"],
                    "source": c["source"],
                    "control_type": c["control_type"],
                    "exam_date": c["exam_date"],
                    "sid_breakdown": c["sid_breakdown"],
                    "total": total,
                    "done": done,
                    "overdue": overdue,
                    "urgent": urgent,
                    "pct": pct,
                    "score": sid_score,
                    "status": status,
                    "icon": icon,
                    "label": label,
                }
            )
        return results

    def get_open_and_recent_tasks(self, user_id: int, limit: int = 8, only_overdue: bool = False) -> list[dict[str, Any]]:
        where_extra = "AND t.is_done = 0 AND t.due_hours < 0" if only_overdue else ""
        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT t.id, t.title, t.kind, t.points, t.due_hours, t.is_done, t.source_type,
                       c.name AS course_name, c.source AS portal
                FROM user_tasks t
                JOIN user_courses c ON c.user_id = t.user_id AND c.code = t.course_code
                WHERE t.user_id = ? {where_extra}
                ORDER BY t.is_done ASC, t.due_hours ASC
                LIMIT ?
                """,
                (user_id, limit),
            ).fetchall()
        return [dict(r) for r in rows]

    def toggle_task(self, user_id: int, task_id: int) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, title, is_done FROM user_tasks WHERE user_id = ? AND id = ?",
                (user_id, task_id),
            ).fetchone()
            if not row:
                return None
            new_val = 0 if row["is_done"] else 1
            conn.execute(
                "UPDATE user_tasks SET is_done = ? WHERE user_id = ? AND id = ?",
                (new_val, user_id, task_id),
            )
            return {"id": row["id"], "title": row["title"], "is_done": bool(new_val)}

    def add_external_task(
        self,
        user_id: int,
        course_code: str,
        title: str,
        due_hours: int,
        source_type: str = "external",
        points: int = 14,
    ) -> int:
        kind = "Групповой дедлайн" if source_type == "crowd" else "Внешняя задача"
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO user_tasks (user_id, course_code, title, kind, points, due_hours, is_done, source_type)
                VALUES (?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (user_id, course_code, title, kind, points, due_hours, source_type),
            )
            return int(cur.lastrowid)

    def get_course_name(self, user_id: int, course_code: str) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT name FROM user_courses WHERE user_id = ? AND code = ?",
                (user_id, course_code),
            ).fetchone()
        return row["name"] if row else course_code
