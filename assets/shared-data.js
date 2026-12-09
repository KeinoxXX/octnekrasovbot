/* ==========================================================================
   «Политех.Пульс» (PolyTrack) — Unified Multi-DL & RUZ Domain Model
   Актуальный демо-профиль группы 5130901/60005 (ИКНК СПбПУ, 1 курс, ID 45394)
   Агрегация порталов: dl.spbstu.ru · dl.phmath-spbstu.ru · dl.hum-spbstu.ru · lms.spbstu.ru
   ========================================================================== */

window.POLYTRACK_CONFIG = {
  botUsername: "OctNekrasovBot",
  groupName: "5130901/60005",
  groupId: 45394,
  institute: "ИКНК СПбПУ · 1 курс",
  semesterTitle: "Осенний семестр 2026 · Предзачётная неделя (07.12 – 13.12)",
  studentGroup: "ИКНК СПбПУ · гр. 5130901/60005",
  weekLabel: "Нечётная неделя · 07.12–13.12.2026",
  lastSyncLabel: "4 портала СДО синхронизированы · РУЗ #45394"
};

(() => {
const STORAGE_KEY = "polytrack_5130901_60005_v3";

const PORTALS = [
  { id: "dl", label: "dl.spbstu.ru", full: "Основной СДО СПбПУ", color: "#165B33", bg: "#E7F2EB", coursesCount: 4 },
  { id: "phmath", label: "dl.phmath-spbstu.ru", full: "СДО ФизМех (Физика / ВМ)", color: "#1D4ED8", bg: "#E8F0FE", coursesCount: 2 },
  { id: "hum", label: "dl.hum-spbstu.ru", full: "СДО Гуманитарного ин-та", color: "#9A3412", bg: "#FEF0E6", coursesCount: 2 },
  { id: "lms", label: "lms.spbstu.ru", full: "Moodle / Единая LMS", color: "#334155", bg: "#ECEFF3", coursesCount: 3 }
];

// Реальное расписание группы 5130901/60005 (из ruz.spbstu.ru/api/v1/ruz/scheduler/45394, нед. 07.12–13.12.2026)
const GROUP_SCHEDULE = [
  {
    weekday: 1,
    shortDay: "Пн",
    dateLabel: "07.12",
    fullDay: "Понедельник, 7 декабря",
    lessons: [
      { time: "12:00–13:40", subject: "Компьютерная алгебра", type: "Лаб", teacher: "Малышев И.А.", place: "3-й уч. корп., 405", portal: "dl", lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8136" },
      { time: "14:00–15:40", subject: "Алгоритмизация и программирование", type: "Лек", teacher: "Хлопин С.В.", place: "Главное здание, 237", portal: "dl", lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8059" },
      { time: "16:00–17:40", subject: "Высшая математика", type: "Пр", teacher: "Солева Н.Ю.", place: "Главное здание, 107", portal: "phmath", lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20397" }
    ]
  },
  {
    weekday: 2,
    shortDay: "Вт",
    dateLabel: "08.12",
    fullDay: "Вторник, 8 декабря",
    isToday: true,
    lessons: [
      { time: "10:00–11:40", subject: "Элективная физическая культура и спорт", type: "Пр", teacher: "Кафедра ФКиС", place: "Спорткомплекс, Секции", portal: "dl", lmsUrl: "" },
      { time: "12:00–13:40", subject: "Введение в профессиональную деятельность", type: "Лек", teacher: "Новопашенный А.Г.", place: "3-й уч. корп., 201", portal: "dl", lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8088" },
      { time: "14:00–15:40", subject: "Физика", type: "Пр", teacher: "Масталиева В.А.", place: "3-й уч. корп., 205", portal: "phmath", lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20408" }
    ]
  },
  {
    weekday: 3,
    shortDay: "Ср",
    dateLabel: "09.12",
    fullDay: "Среда, 9 декабря",
    lessons: [
      { time: "10:00–11:40", subject: "Физика", type: "Лаб", teacher: "Гасумянц В.Э. / Фараджева М.П.", place: "Главное здание, 186 А", portal: "phmath", lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20408" },
      { time: "12:00–13:40", subject: "Физика", type: "Лек", teacher: "Андреева Т.А.", place: "Главное здание, 237", portal: "phmath", lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20408" },
      { time: "14:00–15:40", subject: "Высшая математика", type: "Пр", teacher: "Солева Н.Ю.", place: "Главное здание, 107", portal: "phmath", lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20397" },
      { time: "16:00–17:40", subject: "Основы цифровых технологий", type: "Пр", teacher: "Косторнова А.С.", place: "3-й уч. корп., 404а", portal: "dl", lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8358" }
    ]
  },
  {
    weekday: 4,
    shortDay: "Чт",
    dateLabel: "10.12",
    fullDay: "Четверг, 10 декабря",
    lessons: [
      { time: "10:00–11:40", subject: "Иностранный язык: Базовый курс", type: "Пр", teacher: "Божик С.Л.", place: "11-й уч. корп., 309", portal: "hum", lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20455" },
      { time: "12:00–13:40", subject: "Основы российской государственности", type: "Пр", teacher: "Николаенко Г.А.", place: "3-й уч. корп., 501", portal: "hum", lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8357" },
      { time: "16:00–17:40", subject: "Компьютерная алгебра", type: "Лек", teacher: "Малышев И.А.", place: "3-й уч. корп., 215", portal: "dl", lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8136" },
      { time: "18:00–19:40", subject: "Факультатив по математике", type: "Пр", teacher: "Грищенко А.А.", place: "3-й уч. корп., 201", portal: "phmath", lmsUrl: "" }
    ]
  },
  {
    weekday: 5,
    shortDay: "Пт",
    dateLabel: "11.12",
    fullDay: "Пятница, 11 декабря",
    lessons: [
      { time: "10:00–11:40", subject: "Алгоритмизация и программирование", type: "Лаб", teacher: "Астахов А.М.", place: "3-й уч. корп., 404а", portal: "dl", lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8059" },
      { time: "14:00–15:40", subject: "Высшая математика", type: "Лек", teacher: "Кондратьева Н.В.", place: "3-й уч. корп., 201", portal: "phmath", lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20397" },
      { time: "18:00–19:40", subject: "Факультатив по физике", type: "Пр", teacher: "ФизМех СПбПУ", place: "Главное здание, 237", portal: "phmath", lmsUrl: "" }
    ]
  },
  {
    weekday: 6,
    shortDay: "Сб",
    dateLabel: "12.12",
    fullDay: "Суббота, 12 декабря",
    lessons: [
      { time: "16:00–17:40", subject: "Консультация по закрытию ЛР и СИД", type: "Конс", teacher: "Кафедры ИКНК", place: "Онлайн · dl.spbstu.ru", portal: "lms", lmsUrl: "https://dl.spbstu.ru/" }
    ]
  }
];

// Реальные дисциплины группы 5130901/60005, привязанные к разным порталам СДО и единой ведомости СИД
const INITIAL_COURSES = [
  {
    id: "alg",
    name: "Алгоритмизация и программирование",
    portal: "dl",
    portalLabel: "dl.spbstu.ru",
    lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8059",
    teacher: "Хлопин С.В. / Астахов А.М.",
    controlType: "Экзамен",
    examDate: "14.01.2027",
    targetPass: 31,
    targetAuto: 85,
    baseEarned: 12,
    sidBreakdown: "ЛР 1–2: 16/20 · Тест №1: 6/15 · Практикум C++: 6/15",
    tasks: [
      { id: "alg-1", title: "ЛР №1–2: Указатели и динамические массивы", kind: "Лабораторная", points: 16, dueHours: -240, done: true, sourceType: "moodle", category: "lab" },
      { id: "alg-2", title: "ЛР №3: Рекурсия и быстрая сортировка", kind: "Лабораторная", points: 22, dueHours: -72, done: false, sourceType: "moodle", category: "lab" },
      { id: "alg-3", title: "ЛР №4: Связные списки и стек (защита в 404а)", kind: "Лабораторная", points: 18, dueHours: -24, done: false, sourceType: "moodle", category: "lab" },
      { id: "alg-4", title: "Итоговый тест СИД: Алгоритмы поиска", kind: "Тест СИД", points: 16, dueHours: 36, done: false, sourceType: "moodle", category: "exam" },
      { id: "alg-5", title: "Допуск к зимнему экзамену (минимум 4 ЛР)", kind: "Экзамен / Допуск", points: 16, dueHours: 168, done: false, sourceType: "moodle", category: "exam" }
    ]
  },
  {
    id: "phys",
    name: "Физика (Механика и термодинамика)",
    portal: "phmath",
    portalLabel: "dl.phmath-spbstu.ru",
    lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20408",
    teacher: "Андреева Т.А. / Масталиева В.А. / Гасумянц В.Э.",
    controlType: "Экзамен",
    examDate: "19.01.2027",
    targetPass: 31,
    targetAuto: 85,
    baseEarned: 22,
    sidBreakdown: "СИД-тест Механика: 18/20 · ЛР 1.01–1.03: 20/25 · Коллоквиум: 14/20",
    tasks: [
      { id: "ph-1", title: "Отчёт ЛР №1.01–1.02 (ГЗ 186 А)", kind: "Лабораторная", points: 18, dueHours: -300, done: true, sourceType: "moodle", category: "lab" },
      { id: "ph-2", title: "Защита ЛР №1.04: Маятник Обербека (просрочка)", kind: "Лабораторная", points: 16, dueHours: -48, done: false, sourceType: "moodle", category: "lab" },
      { id: "ph-3", title: "СИД-тест №2: Законы сохранения и МКТ", kind: "Тест СИД", points: 22, dueHours: 6, done: false, sourceType: "moodle", category: "exam" },
      { id: "ph-4", title: "Устный коллоквиум по динамике (из чата группы)", kind: "Коллоквиум", points: 22, dueHours: 48, done: true, sourceType: "external", category: "exam" }
    ]
  },
  {
    id: "math",
    name: "Высшая математика",
    portal: "phmath",
    portalLabel: "dl.phmath-spbstu.ru",
    lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20397",
    teacher: "Кондратьева Н.В. / Солева Н.Ю.",
    controlType: "Экзамен",
    examDate: "23.01.2027",
    targetPass: 31,
    targetAuto: 85,
    baseEarned: 24,
    sidBreakdown: "ИДЗ №1 Пределы: 18/20 · КТ №1 Производные: 19/20 · СИД-модуль 1–2: 17/20",
    tasks: [
      { id: "ma-1", title: "ИДЗ №1: Пределы и непрерывность функций", kind: "ИДЗ", points: 18, dueHours: -420, done: true, sourceType: "moodle", category: "lab" },
      { id: "ma-2", title: "Контрольная точка №1: Дифференцирование", kind: "Контрольная", points: 20, dueHours: -200, done: true, sourceType: "moodle", category: "exam" },
      { id: "ma-3", title: "СИД-тест: Матрицы и линейная алгебра", kind: "Тест СИД", points: 18, dueHours: -36, done: false, sourceType: "moodle", category: "exam" },
      { id: "ma-4", title: "Типовой расчёт №2: Интегральное исчисление", kind: "Типовой расчёт", points: 20, dueHours: 48, done: false, sourceType: "moodle", category: "lab" }
    ]
  },
  {
    id: "calg",
    name: "Компьютерная алгебра",
    portal: "dl",
    portalLabel: "dl.spbstu.ru",
    lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8136",
    teacher: "Малышев И.А.",
    controlType: "Диф. зачёт",
    examDate: "25.12.2026",
    targetPass: 60,
    targetAuto: 80,
    baseEarned: 26,
    sidBreakdown: "ЛР №1–3 (405 ауд.): 38/40 · Тест СИД: 20/20",
    tasks: [
      { id: "ca-1", title: "ЛР №1–2: Символьные вычисления и полиномы", kind: "Лабораторная", points: 20, dueHours: -360, done: true, sourceType: "moodle", category: "lab" },
      { id: "ca-2", title: "ЛР №3: Алгоритм Евклида и разложения", kind: "Лабораторная", points: 20, dueHours: -140, done: true, sourceType: "moodle", category: "lab" },
      { id: "ca-3", title: "СИД-тест по модулю 1–2 на dl.spbstu.ru", kind: "Тест СИД", points: 18, dueHours: -40, done: true, sourceType: "moodle", category: "exam" },
      { id: "ca-4", title: "Финальная ЛР №4: Системы полиномиальных уравнений", kind: "Лабораторная", points: 16, dueHours: 144, done: false, sourceType: "moodle", category: "lab" }
    ]
  },
  {
    id: "oct",
    name: "Основы цифровых технологий",
    portal: "dl",
    portalLabel: "dl.spbstu.ru",
    lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8358",
    teacher: "Косторнова А.С.",
    controlType: "Зачёт",
    examDate: "23.12.2026",
    targetPass: 60,
    targetAuto: 80,
    baseEarned: 28,
    sidBreakdown: "Практики 1–4: 40/45 · Итоговый проект: 18/20",
    tasks: [
      { id: "oc-1", title: "Практические работы №1–3 (3-й корп. 404а)", kind: "Практика", points: 24, dueHours: -300, done: true, sourceType: "moodle", category: "lab" },
      { id: "oc-2", title: "Тест СИД: Архитектура цифровых сервисов", kind: "Тест СИД", points: 24, dueHours: -96, done: true, sourceType: "moodle", category: "exam" },
      { id: "oc-3", title: "Защита итогового проекта «Политех.Пульс»", kind: "Проект", points: 24, dueHours: 24, done: true, sourceType: "external", category: "exam" }
    ]
  },
  {
    id: "org",
    name: "Основы российской государственности",
    portal: "hum",
    portalLabel: "dl.hum-spbstu.ru",
    lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8357",
    teacher: "Николаенко Г.А.",
    controlType: "Зачёт",
    examDate: "24.12.2026",
    targetPass: 60,
    targetAuto: 80,
    baseEarned: 24,
    sidBreakdown: "Семинары 1–5: 32/35 · Тест на dl.hum-spbstu.ru: 22/25",
    tasks: [
      { id: "or-1", title: "Онлайн-тест модулей 1–3 на dl.hum-spbstu.ru", kind: "Тест СИД", points: 24, dueHours: -220, done: true, sourceType: "moodle", category: "exam" },
      { id: "or-2", title: "Аналитическое эссе (срок уточнён старостой)", kind: "Эссе", points: 26, dueHours: -20, done: false, sourceType: "crowd", category: "lab" },
      { id: "or-3", title: "Итоговый зачётный семинар (3-й корп., 501)", kind: "Зачёт", points: 26, dueHours: 96, done: true, sourceType: "moodle", category: "exam" }
    ]
  },
  {
    id: "eng",
    name: "Иностранный язык: Базовый курс",
    portal: "hum",
    portalLabel: "dl.hum-spbstu.ru",
    lmsUrl: "https://lms.spbstu.ru/course/view.php?id=20455",
    teacher: "Божик С.Л.",
    controlType: "Зачёт",
    examDate: "24.12.2026",
    targetPass: 60,
    targetAuto: 80,
    baseEarned: 28,
    sidBreakdown: "Unit Tests 1–4: 38/40 · Speaking / Essay: 22/25",
    tasks: [
      { id: "en-1", title: "Unit 1–3 Grammar & Reading Tests (lms.spbstu.ru)", kind: "Тест СИД", points: 26, dueHours: -280, done: true, sourceType: "moodle", category: "exam" },
      { id: "en-2", title: "Устная презентация по специальности (11-й корп., 309)", kind: "Практика", points: 24, dueHours: -80, done: true, sourceType: "moodle", category: "lab" },
      { id: "en-3", title: "Итоговый онлайн-тест СИД (Unit 4)", kind: "Тест СИД", points: 22, dueHours: 72, done: true, sourceType: "moodle", category: "exam" }
    ]
  },
  {
    id: "vpd",
    name: "Введение в профессиональную деятельность",
    portal: "dl",
    portalLabel: "dl.spbstu.ru",
    lmsUrl: "https://dl.spbstu.ru/course/view.php?id=8088",
    teacher: "Новопашенный А.Г.",
    controlType: "Зачёт",
    examDate: "22.12.2026",
    targetPass: 60,
    targetAuto: 80,
    baseEarned: 30,
    sidBreakdown: "Конспекты лекций: 30/30 · Тест СИД: 26/30",
    tasks: [
      { id: "vp-1", title: "Вводный тест ИКНК на dl.spbstu.ru", kind: "Тест СИД", points: 35, dueHours: -260, done: true, sourceType: "moodle", category: "exam" },
      { id: "vp-2", title: "Отчёт по профориентационному модулю", kind: "Отчёт", points: 35, dueHours: -100, done: true, sourceType: "moodle", category: "lab" }
    ]
  }
];

const STREAM_WEEKS = [
  { week: 1, count: 2, level: "low", title: "Вводная неделя", details: ["Вводный инструктаж ИКНК (Введение в проф. деятельность)", "Распределение бригад по физике (ГЗ 186 А)"] },
  { week: 2, count: 3, level: "low", title: "Старт практикумов", details: ["ЛР №1 по Алгоритмизации (dl.spbstu.ru)", "Допуск к ЛР №1.01 по Физике (dl.phmath-spbstu.ru)"] },
  { week: 3, count: 4, level: "low", title: "Штатный ритм", details: ["ЛР №1 по Компьютерной алгебре", "Unit 1 Test по Иностранному языку (dl.hum-spbstu.ru)"] },
  { week: 4, count: 6, level: "mid", title: "Первые рубежи", details: ["ИДЗ №1 по Высшей математике", "Защита ЛР №1.01 по Физике", "Тест модуля 1 по ОРГ (dl.hum-spbstu.ru)"] },
  { week: 5, count: 5, level: "mid", title: "Текущий контроль", details: ["ЛР №2 по Алгоритмизации", "Практика №2 по Основам цифровых технологий"] },
  { week: 6, count: 6, level: "mid", title: "Накопление практик", details: ["ЛР №2 по Компьютерной алгебре", "Unit 2 Test по Иностранному языку"] },
  { week: 7, count: 7, level: "mid", title: "Предаттестационная неделя", details: ["Подготовка к КТ №1 по Высшей математике", "Отчёт ЛР №1.03 по Физике", "Вводный тест по ВПД"] },
  { week: 8, count: 12, level: "high", title: "Пик №1 · Межсессионная аттестация", details: ["Контрольная точка №1 по Высшей математике (dl.phmath)", "СИД-тест №1 по Физике", "Защита ЛР №1–2 по Алгоритмизации (dl.spbstu)", "Тест модулей 1–2 по ОРГ (dl.hum)", "Срез по Компьютерной алгебре"] },
  { week: 9, count: 3, level: "low", title: "Спад после аттестации", details: ["Разбор итогов аттестации в ИКНК", "Выдача тем итоговых проектов по ОЦТ"] },
  { week: 10, count: 5, level: "mid", title: "Второй модуль", details: ["ЛР №3 по Компьютерной алгебре", "ЛР №3 по Алгоритмизации (рекурсия)"] },
  { week: 11, count: 6, level: "mid", title: "Практикумы модуля 2", details: ["ЛР №1.04 по Физике (ГЗ 186 А)", "Unit 3 по Иностранному языку"] },
  { week: 12, count: 6, level: "mid", title: "Подготовка к рубежу", details: ["Типовой расчёт по Высшей математике", "Практики №3–4 по ОЦТ"] },
  { week: 13, count: 8, level: "mid", title: "Предзащиты и СИД", details: ["СИД-тест по матрицам (Высшая математика)", "Эссе по ОРГ (dl.hum-spbstu.ru)", "ЛР №4 по Алгоритмизации (404а)"] },
  { week: 14, count: 10, level: "high", title: "Закрытие лабораторных", details: ["Закрытие долгов по ЛР Физики", "Итоговый тест СИД по Компьютерной алгебре", "Устная презентация по Иностранному языку"] },
  { week: 15, count: 14, level: "high", title: "Пик №2 · Текущая неделя (07.12–13.12)", details: ["СИД-тест №2 по Физике (через 6 ч, dl.phmath)", "Защита ЛР №3–4 по Алгоритмизации (dl.spbstu)", "Типовой расчёт №2 по Высшей математике", "Защита проекта по ОЦТ (404а)", "Эссе по ОРГ (dl.hum-spbstu.ru)"] },
  { week: 16, count: 10, level: "high", title: "Зачётная неделя (21.12–26.12)", details: ["Зачёты: ОЦТ, ОРГ, Иностранный язык, ВПД", "Диф. зачёт: Компьютерная алгебра", "Проставление допусков к январским экзаменам по СИД"] }
];

function cloneDefaultCourses() {
  if (typeof structuredClone === "function") {
    return structuredClone(INITIAL_COURSES);
  }
  return JSON.parse(JSON.stringify(INITIAL_COURSES));
}

function escapeHTML(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function pluralRu(n, one, few, many) {
  const abs = Math.abs(Number(n) || 0);
  const mod100 = abs % 100;
  const mod10 = abs % 10;
  if (mod100 >= 11 && mod100 <= 19) return many;
  if (mod10 === 1) return one;
  if (mod10 >= 2 && mod10 <= 4) return few;
  return many;
}

function controlTypeDative(controlType) {
  const map = {
    "Экзамен": "экзамену",
    "Зачёт": "зачёту",
    "Диф. зачёт": "диф. зачёту"
  };
  return map[controlType] || String(controlType || "сессии").toLowerCase();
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

function getPortalMeta(portalId) {
  return PORTALS.find(p => p.id === portalId) || PORTALS[0];
}

function evaluateCourse(course) {
  const totalTasks = course.tasks.length;
  const doneTasks = course.tasks.filter(t => t.done).length;
  const overdueTasks = course.tasks.filter(t => !t.done && t.dueHours < 0).length;
  const urgentTasks = course.tasks.filter(t => !t.done && t.dueHours >= 0 && t.dueHours <= 48).length;

  const maxTaskPoints = course.tasks.reduce((s, t) => s + t.points, 0);
  const earnedTaskPoints = course.tasks.filter(t => t.done).reduce((s, t) => s + t.points, 0);
  const totalMax = course.baseEarned + maxTaskPoints;
  const sidScore = Math.min(100, Math.round(((course.baseEarned + earnedTaskPoints) / Math.max(1, totalMax)) * 100));
  const completionPct = totalTasks > 0 ? Math.round((doneTasks / totalTasks) * 100) : 100;

  let status = "ok";
  let statusLabel = sidScore >= course.targetAuto ? "Автомат" : "Допуск по графику";
  let reason = `СИД: ${sidScore}/100 · сдано ${doneTasks} из ${totalTasks} работ`;

  const isExam = course.controlType === "Экзамен";
  const passThreshold = isExam ? 31 : (course.targetPass || 60);

  if (sidScore < passThreshold || overdueTasks >= 2 || completionPct < 50) {
    status = "crit";
    statusLabel = sidScore < passThreshold ? "Недопуск" : "Риск недопуска";
    if (sidScore < passThreshold) {
      reason = isExam
        ? `СИД ${sidScore}/100 (< 31) · недопуск к экзамену (на экз. макс. +30 б.)`
        : `СИД ${sidScore}/100 (< ${passThreshold}) · недопуск к ${controlTypeDative(course.controlType)}`;
    } else if (overdueTasks >= 2) {
      reason = `Просрочено работ: ${overdueTasks} · риск недопуска к ${controlTypeDative(course.controlType)}`;
    } else {
      reason = `Сдано ${doneTasks} из ${totalTasks} работ · требуется срочная отработка`;
    }
  } else if (overdueTasks === 1 || (isExam && sidScore < 60) || urgentTasks > 0 || completionPct < 80) {
    status = "warn";
    statusLabel = overdueTasks === 1 ? "Есть просрочка" : (isExam && sidScore < 60 ? "Допуск (добор)" : "Близкий рубеж");
    const remaining = Math.max(0, totalTasks - doneTasks);
    if (overdueTasks === 1) {
      reason = `1 просроченная работа · СИД ${sidScore}/100`;
    } else if (isExam && sidScore < 60) {
      reason = `Допуск к экз. есть (≥ 31 б.) · до 60 б. нужно +${60 - sidScore} б.`;
    } else if (urgentTasks > 0) {
      reason = `Рубеж ≤ 48 ч · СИД ${sidScore}/100`;
    } else if (sidScore >= course.targetAuto) {
      reason = `СИД ${sidScore}/100 · ${pluralRu(remaining, "осталась", "осталось", "осталось")} ${remaining} ${pluralRu(remaining, "работа", "работы", "работ")}`;
    } else {
      reason = `СИД ${sidScore}/100 · до автомата +${Math.max(1, course.targetAuto - sidScore)} б.`;
    }
  }

  let sidVerdict = isExam ? "Недопуск (< 31 б.)" : "Недопуск к зачёту";
  if (sidScore >= 90) sidVerdict = "Автомат «Отлично»";
  else if (sidScore >= course.targetAuto) sidVerdict = course.controlType === "Зачёт" ? "Зачёт автоматом" : "Автомат «Хорошо»";
  else if (sidScore >= 60) sidVerdict = isExam ? "Уверенный допуск" : "Зачёт набран";
  else if (sidScore >= passThreshold) sidVerdict = "Допуск к экзамену";

  return {
    totalTasks,
    doneTasks,
    overdueTasks,
    urgentTasks,
    completionPct,
    currentPoints: sidScore,
    sidScore,
    sidVerdict,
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
  if (dueHours <= 48) return `Через ${dueHours} ч`;
  const days = Math.round(dueHours / 24);
  return `Через ${days} дн.`;
}

function getWhatIfPresets(coursesList) {
  const list = Array.isArray(coursesList) && coursesList.length ? coursesList : INITIAL_COURSES;
  return list
    .map(c => {
      const ev = evaluateCourse(c);
      const pending = c.tasks.filter(t => !t.done);
      const totalMax = c.baseEarned + c.tasks.reduce((s, t) => s + t.points, 0);
      const pendingSlots = pending.slice(0, 3).map(t => ({
        title: t.title,
        kind: t.kind,
        maxPoints: Math.max(1, Math.round((t.points / Math.max(1, totalMax)) * 100))
      }));
      return {
        id: c.id,
        name: c.name,
        portal: c.portal,
        portalLabel: c.portalLabel,
        controlType: c.controlType,
        targetPass: c.targetPass,
        targetAuto: c.targetAuto,
        baseSid: ev.sidScore,
        slots: pendingSlots
      };
    })
    .filter(p => p.slots.length > 0);
}

window.PolyTrackModel = {
  STORAGE_KEY,
  PORTALS,
  GROUP_SCHEDULE,
  STREAM_WEEKS,
  getPortalMeta,
  loadCourses: loadPolytrackCourses,
  saveCourses: savePolytrackCourses,
  resetCourses: resetPolytrackCourses,
  evaluateCourse,
  formatDueLabel,
  escapeHTML,
  pluralRu,
  getWhatIfPresets
};
})();
