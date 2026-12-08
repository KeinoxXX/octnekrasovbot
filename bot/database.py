from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Any, Iterator

# Начальный демо-профиль студента СПбПУ (Осенний семестр, Неделя 11 из 16)
SEED_COURSES = [
    ("alg", "Алгоритмы и структуры данных", "dl.spbstu.ru · Moodle API", 34),
    ("db", "Базы данных", "СДО ИКНК · Moodle API", 18),
    ("phys", "Общая физика: Электромагнетизм", "Кафедра физики · СДО + РУЗ", 16),
    ("math", "Математический анализ", "dl.spbstu.ru · Moodle API", 22),
    ("hist", "История России", "dl.spbstu.ru + Краудсорсинг старост", 24),
]

SEED_TASKS = [
    # (course_code, title, kind, points, due_hours, is_done, source_type)
    ("alg", "ЛР №1: Хеш-таблицы и коллизии", "Лабораторная", 12, -120, 1, "moodle"),
    ("alg", "ЛР №2: Сбалансированные АВЛ-деревья", "Лабораторная", 14, -72, 0, "moodle"),
    ("alg", "Практика №3: Алгоритм Дейкстры", "Практика", 14, -24, 0, "moodle"),
    ("alg", "ЛР №4: Поиск подстрок (КМП)", "Лабораторная", 16, 36, 0, "moodle"),
    ("alg", "Защита расчётно-графической работы", "РГР", 22, 240, 1, "moodle"),

    ("db", "ЛР №1: Инфологическое проектирование ER", "Лабораторная", 14, -360, 1, "moodle"),
    ("db", "ЛР №2: Реляционная схема и DDL", "Лабораторная", 16, -210, 1, "moodle"),
    ("db", "Тест №1: Реляционная алгебра", "Тест СДО", 14, -90, 1, "moodle"),
    ("db", "ЛР №4: Нормализация до 3НФ и BCNF", "Лабораторная", 18, 6, 0, "moodle"),
    ("db", "Индексы и план запросов EXPLAIN", "Курсовой этап", 20, 168, 0, "moodle"),

    ("phys", "Отчёт ЛР №2.01: Электростатическое поле", "Лабораторная", 16, -300, 1, "moodle"),
    ("phys", "Отчёт ЛР №2.04: Закон Био—Савара—Лапласа", "Лабораторная", 16, -48, 0, "moodle"),
    ("phys", "Рубежный тест №2: Уравнения Максвелла", "Рубежный контроль", 20, 48, 0, "moodle"),
    ("phys", "Конспект коллоквиума (устно на лекции)", "Коллоквиум", 16, 96, 1, "external"),

    ("math", "Мини-тест №1: Несобственные интегралы", "Тест СДО", 12, -520, 1, "moodle"),
    ("math", "ИДЗ №1: Кратные и криволинейные интегралы", "ИДЗ", 16, -420, 1, "moodle"),
    ("math", "Контрольная точка №1: Числовые ряды", "Контрольная", 18, -200, 1, "moodle"),
    ("math", "Коллоквиум по признакам сходимости", "Коллоквиум", 14, -110, 1, "moodle"),
    ("math", "ИДЗ №2: Функциональные ряды и Фурье", "ИДЗ", 18, -30, 1, "moodle"),
    ("math", "Финальный тест допуска к автомату", "Тест СДО", 14, 192, 0, "moodle"),

    ("hist", "Тест по модулю 1–2 в Moodle", "Тест СДО", 20, -320, 1, "moodle"),
    ("hist", "Аналитическое эссе по источникам", "Эссе", 24, -110, 1, "moodle"),
    ("hist", "Доклад на семинаре (дата от старосты 14/18)", "Семинар", 18, 120, 1, "crowd"),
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
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS user_courses (
                    user_id INTEGER NOT NULL,
                    code TEXT NOT NULL,
                    name TEXT NOT NULL,
                    source TEXT NOT NULL,
                    base_earned INTEGER NOT NULL,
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

    def ensure_user_seeded(self, user_id: int, full_name: str) -> None:
        with self._connect() as conn:
            row = conn.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,)).fetchone()
            if row:
                return
            conn.execute("INSERT INTO users (user_id, full_name) VALUES (?, ?)", (user_id, full_name))
            self._seed_for_user(conn, user_id)

    def reset_user(self, user_id: int, full_name: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM user_tasks WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM user_courses WHERE user_id = ?", (user_id,))
            conn.execute(
                "INSERT OR REPLACE INTO users (user_id, full_name) VALUES (?, ?)",
                (user_id, full_name),
            )
            self._seed_for_user(conn, user_id)

    def _seed_for_user(self, conn: sqlite3.Connection, user_id: int) -> None:
        conn.executemany(
            "INSERT INTO user_courses (user_id, code, name, source, base_earned) VALUES (?, ?, ?, ?, ?)",
            [(user_id, c[0], c[1], c[2], c[3]) for c in SEED_COURSES],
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
                "SELECT code, name, source, base_earned FROM user_courses WHERE user_id = ?",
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
            score = min(100, round(((c["base_earned"] + earned_pts) / max(1, c["base_earned"] + max_pts)) * 100))
            pct = round((done / total) * 100) if total else 100

            if overdue >= 2 or pct < 50:
                status = "crit"
                icon = "🔴"
                label = "Риск недопуска"
            elif overdue == 1 or pct <= 80 or urgent > 0:
                status = "warn"
                icon = "🟡"
                label = "Внимание / Рубеж"
            else:
                status = "ok"
                icon = "🟢"
                label = "Допуск по графику"

            results.append(
                {
                    "code": c["code"],
                    "name": c["name"],
                    "source": c["source"],
                    "total": total,
                    "done": done,
                    "overdue": overdue,
                    "urgent": urgent,
                    "pct": pct,
                    "score": score,
                    "status": status,
                    "icon": icon,
                    "label": label,
                }
            )
        return results

    def get_open_and_recent_tasks(self, user_id: int, limit: int = 8) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT t.id, t.title, t.kind, t.points, t.due_hours, t.is_done, t.source_type,
                       c.name AS course_name
                FROM user_tasks t
                JOIN user_courses c ON c.user_id = t.user_id AND c.code = t.course_code
                WHERE t.user_id = ?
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
