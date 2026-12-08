/* ==========================================================================
   «Политех.Пульс» (PolyTrack) — Shared Domain Model & State Engine
   Used by both index.html (Interactive Presentation) and app.html (Mini App)
   ========================================================================== */

window.POLYTRACK_CONFIG = {
  botUsername: "OctNekrasovBot",
  semesterTitle: "Осенний семестр · Неделя 11 из 16",
  studentGroup: "ИКНК СПбПУ · гр. 5130904/30102",
  lastSyncLabel: "dl.spbstu.ru · синхр. 12 мин назад (Redis TTL 45m)"
};

const STORAGE_KEY = "polytrack_demo_state_v1";

const INITIAL_COURSES = [
  {
    id: "alg",
    name: "Алгоритмы и структуры данных",
    source: "dl.spbstu.ru · Moodle API",
    teacher: "доц. Смирнов А.В.",
    targetPass: 60,
    targetAuto: 85,
    baseEarned: 34,
    tasks: [
      { id: "alg-1", title: "ЛР №1: Хеш-таблицы и коллизии", kind: "Лабораторная", points: 12, dueHours: -120, done: true, sourceType: "moodle" },
      { id: "alg-2", title: "ЛР №2: Сбалансированные АВЛ-деревья", kind: "Лабораторная", points: 14, dueHours: -72, done: false, sourceType: "moodle" },
      { id: "alg-3", title: "Практика №3: Алгоритм Дейкстры", kind: "Практика", points: 14, dueHours: -24, done: false, sourceType: "moodle" },
      { id: "alg-4", title: "ЛР №4: Поиск подстрок (КМП)", kind: "Лабораторная", points: 16, dueHours: 36, done: false, sourceType: "moodle" },
      { id: "alg-5", title: "Защита расчётно-графической работы", kind: "РГР", points: 22, dueHours: 240, done: true, sourceType: "moodle" }
    ]
  },
  {
    id: "db",
    name: "Базы данных",
    source: "СДО ИКНК · Moodle API",
    teacher: "ст. преп. Ковалёва Е.И.",
    targetPass: 60,
    targetAuto: 80,
    baseEarned: 18,
    tasks: [
      { id: "db-1", title: "ЛР №1: Инфологическое проектирование ER", kind: "Лабораторная", points: 14, dueHours: -360, done: true, sourceType: "moodle" },
      { id: "db-2", title: "ЛР №2: Реляционная схема и DDL", kind: "Лабораторная", points: 16, dueHours: -210, done: true, sourceType: "moodle" },
      { id: "db-3", title: "Тест №1: Реляционная алгебра", kind: "Тест СДО", points: 14, dueHours: -90, done: true, sourceType: "moodle" },
      { id: "db-4", title: "ЛР №4: Нормализация до 3НФ и BCNF", kind: "Лабораторная", points: 18, dueHours: 6, done: false, sourceType: "moodle" },
      { id: "db-5", title: "Индексы и план запросов EXPLAIN", kind: "Курсовой этап", points: 20, dueHours: 168, done: false, sourceType: "moodle" }
    ]
  },
  {
    id: "phys",
    name: "Общая физика: Электромагнетизм",
    source: "Кафедра физики · СДО + РУЗ",
    teacher: "проф. Лебедев И.Н.",
    targetPass: 60,
    targetAuto: 85,
    baseEarned: 16,
    tasks: [
      { id: "ph-1", title: "Отчёт ЛР №2.01: Электростатическое поле", kind: "Лабораторная", points: 16, dueHours: -300, done: true, sourceType: "moodle" },
      { id: "ph-2", title: "Отчёт ЛР №2.04: Закон Био—Савара—Лапласа", kind: "Лабораторная", points: 16, dueHours: -48, done: false, sourceType: "moodle" },
      { id: "ph-3", title: "Рубежный тест №2: Уравнения Максвелла", kind: "Рубежный контроль", points: 20, dueHours: 48, done: false, sourceType: "moodle" },
      { id: "ph-4", title: "Конспект коллоквиума (выдано устно на лекции)", kind: "Коллоквиум", points: 16, dueHours: 96, done: true, sourceType: "external" }
    ]
  },
  {
    id: "math",
    name: "Математический анализ",
    source: "dl.spbstu.ru · Moodle API",
    teacher: "доц. Орлова Н.П.",
    targetPass: 60,
    targetAuto: 85,
    baseEarned: 22,
    tasks: [
      { id: "ma-0", title: "Мини-тест №1: Несобственные интегралы", kind: "Тест СДО", points: 12, dueHours: -520, done: true, sourceType: "moodle" },
      { id: "ma-1", title: "ИДЗ №1: Кратные и криволинейные интегралы", kind: "ИДЗ", points: 16, dueHours: -420, done: true, sourceType: "moodle" },
      { id: "ma-2", title: "Контрольная точка №1: Числовые ряды", kind: "Контрольная", points: 18, dueHours: -200, done: true, sourceType: "moodle" },
      { id: "ma-3", title: "Коллоквиум по признакам сходимости", kind: "Коллоквиум", points: 14, dueHours: -110, done: true, sourceType: "moodle" },
      { id: "ma-4", title: "ИДЗ №2: Функциональные ряды и Фурье", kind: "ИДЗ", points: 18, dueHours: -30, done: true, sourceType: "moodle" },
      { id: "ma-5", title: "Финальный тест допуска к автомату", kind: "Тест СДО", points: 14, dueHours: 192, done: false, sourceType: "moodle" }
    ]
  },
  {
    id: "hist",
    name: "История России",
    source: "dl.spbstu.ru + Краудсорсинг старост",
    teacher: "доц. Захаров В.М.",
    targetPass: 60,
    targetAuto: 80,
    baseEarned: 24,
    tasks: [
      { id: "hi-1", title: "Тест по модулю 1–2 в Moodle", kind: "Тест СДО", points: 20, dueHours: -320, done: true, sourceType: "moodle" },
      { id: "hi-2", title: "Аналитическое эссе по источникам", kind: "Эссе", points: 24, dueHours: -110, done: true, sourceType: "moodle" },
      { id: "hi-3", title: "Доклад на семинаре (дата подтверждена старостой 14/18)", kind: "Семинар", points: 18, dueHours: 120, done: true, sourceType: "crowd" }
    ]
  }
];

const STREAM_WEEKS = [
  { week: 1, count: 2, level: "low", title: "Вводная неделя", details: ["Входное тестирование по иностранному языку", "Регистрация бригад на лабораторный практикум по физике"] },
  { week: 2, count: 3, level: "low", title: "Старт практикумов", details: ["ЛР №1 по Базам данных (выдача)", "Допуск к ЛР №2.01 по Физике"] },
  { week: 3, count: 4, level: "low", title: "Штатный ритм", details: ["ЛР №1 по Алгоритмам", "Мини-тест №1 по Матанализу"] },
  { week: 4, count: 6, level: "mid", title: "Первые отчёты", details: ["Сдача ER-диаграмм (Базы данных)", "Защита ЛР №2.01 (Физика)", "Тест модуля 1 (История)"] },
  { week: 5, count: 5, level: "mid", title: "Текущий контроль", details: ["ИДЗ №1 по Матанализу", "ЛР №2 по Базам данных"] },
  { week: 6, count: 6, level: "mid", title: "Накопление практик", details: ["ЛР №2 по Алгоритмам (АВЛ-деревья)", "Семинарский доклад по Истории"] },
  { week: 7, count: 7, level: "mid", title: "Предаттестационная неделя", details: ["Подготовка к контрольной точке по Матанализу", "Тест №1 по реляционной алгебре", "Отчёт ЛР №2.03 по Физике"] },
  { week: 8, count: 12, level: "high", title: "Пик №1 · Межсессионная аттестация", details: ["Контрольная точка №1 по Матанализу", "Рубежный тест №1 по Общей физике", "Срез по Алгоритмам и структурам данных", "Аттестационный тест по Базам данных", "Эссе по Истории России"] },
  { week: 9, count: 3, level: "low", title: "Спад после рубежа", details: ["Разбор работ аттестационной недели", "Выдача тем курсового проектирования"] },
  { week: 10, count: 5, level: "mid", title: "Второй модуль", details: ["Практика №3 по Алгоритмам (Дейкстра)", "Этап 1 курсового проекта по БД"] },
  { week: 11, count: 7, level: "mid", title: "Текущая неделя (Нед. 11)", details: ["ЛР №4 по Базам данных (через 6 ч)", "Рубежный тест №2 по Физике (через 48 ч)", "ЛР №4 по Алгоритмам (КМП)"] },
  { week: 12, count: 6, level: "mid", title: "Подготовка РГР", details: ["Коллоквиум по электромагнетизму", "Проверка черновиков РГР по Алгоритмам"] },
  { week: 13, count: 7, level: "mid", title: "Предзащиты", details: ["ИДЗ №2 по рядам Фурье", "Индексы и оптимизация запросов (БД)"] },
  { week: 14, count: 10, level: "high", title: "Закрытие лабораторных практикумов", details: ["Финальная защита ЛР по Общей физике", "Защита РГР по Алгоритмам", "Финальный тест допуска по Матанализу"] },
  { week: 15, count: 14, level: "high", title: "Пик №2 · Предзачётное наложение дедлайнов", details: ["Защита курсовой работы по Базам данных", "Итоговый коллоквиум по Общей физике", "Закрытие всех долгов по Алгоритмам", "Итоговый тест по Матанализу", "Зачётный семинар по Истории России"] },
  { week: 16, count: 9, level: "high", title: "Зачётная неделя", details: ["Проставление допусков и автоматов в ведомости", "Отработка задолженностей перед экзаменационной сессией"] }
];

function cloneDefaultCourses() {
  return JSON.parse(JSON.stringify(INITIAL_COURSES));
}

function loadPolytrackCourses() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return cloneDefaultCourses();
    const parsed = JSON.parse(raw);
    if (Array.isArray(parsed) && parsed.length > 0) return parsed;
  } catch (_) {}
  return cloneDefaultCourses();
}

function savePolytrackCourses(courses) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(courses));
  } catch (_) {}
}

function resetPolytrackCourses() {
  const fresh = cloneDefaultCourses();
  savePolytrackCourses(fresh);
  return fresh;
}

/**
 * Расчёт «Светофора» по дисциплине:
 * - Зелёный (ok): сдано > 80% текущих работ И нет просроченных задач
 * - Красный (crit): сдано < 50% работ ИЛИ >= 2 просроченных заданий
 * - Жёлтый (warn): промежуточное состояние (1 просроченное задание или приближается рубеж <= 48ч)
 */
function evaluateCourse(course) {
  const totalTasks = course.tasks.length;
  const doneTasks = course.tasks.filter(t => t.done).length;
  const overdueTasks = course.tasks.filter(t => !t.done && t.dueHours < 0).length;
  const urgentTasks = course.tasks.filter(t => !t.done && t.dueHours >= 0 && t.dueHours <= 48).length;

  const maxTaskPoints = course.tasks.reduce((s, t) => s + t.points, 0);
  const earnedTaskPoints = course.tasks.filter(t => t.done).reduce((s, t) => s + t.points, 0);
  const totalMax = course.baseEarned + maxTaskPoints;
  const currentPoints = Math.min(100, Math.round(((course.baseEarned + earnedTaskPoints) / Math.max(1, totalMax)) * 100));
  const completionPct = totalTasks > 0 ? Math.round((doneTasks / totalTasks) * 100) : 100;

  let status = "ok";
  let statusLabel = "Допуск по графику";
  let reason = `Сдано ${doneTasks} из ${totalTasks} работ (${completionPct}%)`;

  if (overdueTasks >= 2 || completionPct < 50) {
    status = "crit";
    statusLabel = "Риск недопуска";
    reason = overdueTasks >= 2
      ? `Просрочено работ: ${overdueTasks} · нужна срочная отработка`
      : `Низкий процент сдачи (${completionPct}%) · угроза недопуска`;
  } else if (overdueTasks === 1 || completionPct <= 80 || urgentTasks > 0) {
    status = "warn";
    statusLabel = overdueTasks === 1 ? "Есть задолженность" : "Близкий рубеж";
    reason = overdueTasks === 1
      ? `1 просроченная работа${urgentTasks ? " + рубеж ≤ 48 ч" : ""}`
      : urgentTasks > 0
        ? `Дедлайн в ближайшие 48 ч · сдано ${completionPct}%`
        : `Сдано ${completionPct}% работ (до зелёной зоны > 80%)`;
  }

  return {
    totalTasks,
    doneTasks,
    overdueTasks,
    urgentTasks,
    completionPct,
    currentPoints,
    status,
    statusLabel,
    reason
  };
}

function formatDueLabel(dueHours, done) {
  if (done) return "Сдано";
  if (dueHours < 0) {
    const days = Math.max(1, Math.round(Math.abs(dueHours) / 24));
    return `Просрочено · ${days} дн.`;
  }
  if (dueHours <= 12) return `Через ${dueHours} ч`;
  if (dueHours <= 48) return `Через ${dueHours} ч`;
  const days = Math.round(dueHours / 24);
  return `Через ${days} дн.`;
}

window.PolyTrackModel = {
  STREAM_WEEKS,
  loadCourses: loadPolytrackCourses,
  saveCourses: savePolytrackCourses,
  resetCourses: resetPolytrackCourses,
  evaluateCourse,
  formatDueLabel
};
