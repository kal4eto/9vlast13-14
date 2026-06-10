const WORKOUTS = {
  chest: {
    label: "Гърди",
    emoji: "🫁",
    exercises: [
      { name: "Лицеви опори", equipment: "Без уред", reps: "4 x 15" },
      { name: "Лег преса с щанга", equipment: "Щанга", reps: "4 x 10" },
      { name: "Преса с дъмбели", equipment: "Дъмбели", reps: "4 x 10" },
      { name: "Кросоувър на скрипец", equipment: "Скрипец", reps: "3 x 12" },
      { name: "Лицеви на успоредка", equipment: "Успоредка", reps: "3 x 10" },
      { name: "Разтваряне с дъмбели", equipment: "Дъмбели", reps: "3 x 12" },
    ],
  },
  back: {
    label: "Гръб",
    emoji: "🔙",
    exercises: [
      { name: "Набирания", equipment: "Лост", reps: "4 x 8" },
      { name: "Лат машина", equipment: "Скрипец", reps: "4 x 10" },
      { name: "Гребане с щанга", equipment: "Щанга", reps: "4 x 10" },
      { name: "Гребане с дъмбел", equipment: "Дъмбел", reps: "3 x 12" },
      { name: "Австралийски набирания", equipment: "Нисък лост", reps: "3 x 12" },
      { name: "Хиперекстензия", equipment: "Без уред", reps: "3 x 15" },
    ],
  },
  legs: {
    label: "Крака",
    emoji: "🦵",
    exercises: [
      { name: "Клек с щанга", equipment: "Щанга", reps: "4 x 10" },
      { name: "Напади с дъмбели", equipment: "Дъмбели", reps: "3 x 12" },
      { name: "Лег преса", equipment: "Машина", reps: "4 x 12" },
      { name: "Прасци изправен", equipment: "Машина", reps: "4 x 15" },
      { name: "Мъртва тяга", equipment: "Щанга", reps: "4 x 8" },
      { name: "Клек без тежест", equipment: "Без уред", reps: "3 x 20" },
    ],
  },
  shoulders: {
    label: "Рамене",
    emoji: "🏋️",
    exercises: [
      { name: "Раменна преса", equipment: "Дъмбели", reps: "4 x 10" },
      { name: "Странични повдигания", equipment: "Дъмбели", reps: "3 x 15" },
      { name: "Предни повдигания", equipment: "Дъмбели", reps: "3 x 12" },
      { name: "Разтваряне за заден делт", equipment: "Дъмбели", reps: "3 x 15" },
      { name: "Военна преса", equipment: "Щанга", reps: "4 x 8" },
    ],
  },
  arms: {
    label: "Ръце",
    emoji: "💪",
    exercises: [
      { name: "Бицепсово сгъване", equipment: "Дъмбели", reps: "4 x 12" },
      { name: "Чуково сгъване", equipment: "Дъмбели", reps: "3 x 12" },
      { name: "Трицепс на скрипец", equipment: "Скрипец", reps: "4 x 12" },
      { name: "Френска преса", equipment: "Щанга", reps: "3 x 10" },
      { name: "Тесни лицеви опори", equipment: "Без уред", reps: "3 x 15" },
    ],
  },
  abs: {
    label: "Корем",
    emoji: "🧘",
    exercises: [
      { name: "Коремни преси", equipment: "Без уред", reps: "4 x 20" },
      { name: "Планк", equipment: "Без уред", reps: "4 x 45 сек" },
      { name: "Повдигане на крака", equipment: "Лост", reps: "3 x 12" },
      { name: "Руски въртения", equipment: "Тежест", reps: "3 x 20" },
      { name: "Велосипед", equipment: "Без уред", reps: "3 x 30" },
    ],
  },
  cardio: {
    label: "Кардио",
    emoji: "🏃",
    exercises: [
      { name: "Бягане", equipment: "Без уред", reps: "30 мин" },
      { name: "Скачане на въже", equipment: "Въже", reps: "10 x 1 мин" },
      { name: "Колоездене", equipment: "Колело", reps: "40 мин" },
      { name: "Бърпи", equipment: "Без уред", reps: "5 x 15" },
      { name: "Интервали (HIIT)", equipment: "Без уред", reps: "20 мин" },
    ],
  },
};

const TEMPLATES = [
  {
    id: "push",
    name: "Push ден",
    emoji: "🫁",
    desc: "Гърди, рамене и трицепс",
    exercises: [
      { name: "Лег преса с щанга", reps: "4 x 10" },
      { name: "Раменна преса", reps: "4 x 10" },
      { name: "Лицеви на успоредка", reps: "3 x 10" },
      { name: "Трицепс на скрипец", reps: "4 x 12" },
      { name: "Странични повдигания", reps: "3 x 15" },
    ],
  },
  {
    id: "pull",
    name: "Pull ден",
    emoji: "🔙",
    desc: "Гръб и бицепс",
    exercises: [
      { name: "Набирания", reps: "4 x 8" },
      { name: "Гребане с щанга", reps: "4 x 10" },
      { name: "Лат машина", reps: "4 x 10" },
      { name: "Бицепсово сгъване", reps: "4 x 12" },
      { name: "Чуково сгъване", reps: "3 x 12" },
    ],
  },
  {
    id: "legs",
    name: "Крака",
    emoji: "🦵",
    desc: "Цял долен корпус",
    exercises: [
      { name: "Клек с щанга", reps: "4 x 10" },
      { name: "Мъртва тяга", reps: "4 x 8" },
      { name: "Напади с дъмбели", reps: "3 x 12" },
      { name: "Прасци изправен", reps: "4 x 15" },
    ],
  },
  {
    id: "full",
    name: "Цяло тяло",
    emoji: "🔥",
    desc: "Всички основни групи",
    exercises: [
      { name: "Клек без тежест", reps: "3 x 20" },
      { name: "Лицеви опори", reps: "4 x 15" },
      { name: "Набирания", reps: "3 x 8" },
      { name: "Планк", reps: "3 x 45 сек" },
      { name: "Бърпи", reps: "3 x 15" },
    ],
  },
  {
    id: "cardio",
    name: "Кардио",
    emoji: "🏃",
    desc: "Издръжливост и горене",
    exercises: [
      { name: "Бягане", reps: "30 мин" },
      { name: "Скачане на въже", reps: "10 x 1 мин" },
      { name: "Интервали (HIIT)", reps: "20 мин" },
    ],
  },
  {
    id: "core",
    name: "Корем",
    emoji: "🧘",
    desc: "Корем и стабилност",
    exercises: [
      { name: "Коремни преси", reps: "4 x 20" },
      { name: "Планк", reps: "4 x 45 сек" },
      { name: "Повдигане на крака", reps: "3 x 12" },
      { name: "Велосипед", reps: "3 x 30" },
    ],
  },
  {
    id: "rest",
    name: "Почивка",
    emoji: "😴",
    desc: "Възстановяване",
    exercises: [],
  },
];

const FOODS = [
  { name: "Банан", emoji: "🍌", kcal: 105, protein: 1, price: 0.30 },
  { name: "Ябълка", emoji: "🍎", kcal: 95, protein: 0, price: 0.40 },
  { name: "Овесена каша", emoji: "🥣", kcal: 320, protein: 11, price: 0.50 },
  { name: "Пилешко филе (100g)", emoji: "🍗", kcal: 165, protein: 31, price: 1.20 },
  { name: "Кисело мляко", emoji: "🥛", kcal: 90, protein: 5, price: 0.60 },
  { name: "Яйце", emoji: "🥚", kcal: 78, protein: 6, price: 0.25 },
  { name: "Ориз (порция)", emoji: "🍚", kcal: 200, protein: 4, price: 0.40 },
  { name: "Филия хляб", emoji: "🍞", kcal: 80, protein: 3, price: 0.15 },
  { name: "Сирене (100g)", emoji: "🧀", kcal: 260, protein: 17, price: 1.50 },
  { name: "Риба тон (кутия)", emoji: "🐟", kcal: 130, protein: 29, price: 1.80 },
  { name: "Бадеми (шепа)", emoji: "🌰", kcal: 160, protein: 6, price: 0.90 },
  { name: "Протеинов шейк", emoji: "🥤", kcal: 150, protein: 25, price: 1.50 },
  { name: "Авокадо", emoji: "🥑", kcal: 240, protein: 3, price: 1.00 },
  { name: "Броколи (порция)", emoji: "🥦", kcal: 55, protein: 4, price: 0.70 },
  { name: "Картоф (печен)", emoji: "🥔", kcal: 160, protein: 4, price: 0.30 },
  { name: "Паста (порция)", emoji: "🍝", kcal: 350, protein: 12, price: 0.60 },
  { name: "Шоколад (десерт)", emoji: "🍫", kcal: 230, protein: 3, price: 0.80 },
  { name: "Извара (100g)", emoji: "🍶", kcal: 98, protein: 11, price: 1.00 },
  { name: "Орехи (шепа)", emoji: "🥜", kcal: 185, protein: 4, price: 1.00 },
  { name: "Домат", emoji: "🍅", kcal: 22, protein: 1, price: 0.40 },
  { name: "Краставица", emoji: "🥒", kcal: 16, protein: 1, price: 0.30 },
  { name: "Телешко (100g)", emoji: "🥩", kcal: 250, protein: 26, price: 2.00 },
  { name: "Сьомга (100g)", emoji: "🍣", kcal: 208, protein: 20, price: 2.50 },
  { name: "Кроасан", emoji: "🥐", kcal: 270, protein: 5, price: 0.90 },
  { name: "Мюсли (порция)", emoji: "🥣", kcal: 210, protein: 6, price: 0.70 },
  { name: "Гръцко кисело мляко", emoji: "🍦", kcal: 120, protein: 10, price: 1.10 },
  { name: "Салата зеленчуци", emoji: "🥗", kcal: 70, protein: 2, price: 0.80 },
  { name: "Фурми (шепа)", emoji: "🌴", kcal: 140, protein: 1, price: 0.60 },
];

const PLANS = {
  loss: {
    title: "Отслабване",
    emoji: "🔥",
    meals: [
      "Закуска: овесена каша с горски плодове",
      "Обяд: пилешко филе със салата",
      "Вечеря: риба на скара със зеленчуци",
      "Снакс: ябълка и шепа бадеми",
    ],
    workout: [
      "Кардио 30 мин (бягане/колело)",
      "Кръгова тренировка с ластици",
      "10 000 крачки на ден",
    ],
    tip: "Лек калориен дефицит и повече движение.",
  },
  muscle: {
    title: "Покачване на мускули",
    emoji: "💪",
    meals: [
      "Закуска: омлет с пълнозърнест хляб",
      "Обяд: ориз с говеждо и зеленчуци",
      "Вечеря: извара с ядки",
      "Снакс: банан и протеинов шейк",
    ],
    workout: [
      "Силова тренировка на лостове",
      "Лег преса и раменна преса",
      "Прогресивно натоварване всяка седмица",
    ],
    tip: "Калориен излишък и достатъчно протеин.",
  },
  maintain: {
    title: "Поддръжка",
    emoji: "⚖️",
    meals: [
      "Закуска: кисело мляко с мюсли",
      "Обяд: паста с пиле и зеленчуци",
      "Вечеря: салата с яйце и авокадо",
      "Снакс: плод по избор",
    ],
    workout: [
      "3 тренировки седмично",
      "Комбинация кардио и сила",
      "Активни разходки",
    ],
    tip: "Балансирано хранене и редовно движение.",
  },
};

const DAYS = ["Понеделник", "Вторник", "Сряда", "Четвъртък", "Петък", "Събота", "Неделя"];

window.WORKOUTS = WORKOUTS;
window.TEMPLATES = TEMPLATES;
window.FOODS = FOODS;
window.PLANS = PLANS;
window.DAYS = DAYS;
