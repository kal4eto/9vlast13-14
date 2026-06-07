let foods = [
  { name: "Овесена каша", calories: 320 },
  { name: "Пилешка салата", calories: 450 }
];

let exercises = [
  { name: "Бягане", minutes: 30, burned: 280 }
];

let habits = [
  { name: "Без захар", days: 5 },
  { name: "Без цигари", days: 12 }
];

// NAVIGATION
function goDashboard() {
  window.location.href = "dashboard.html";
}

function goHero() {
  window.location.href = "hero.html";
}

// INIT
if (window.location.pathname.includes("dashboard")) {
  render();
}

// 🍎 ADD FOOD
function addFood() {
  const name = document.getElementById("foodInput").value;
  const cal = Number(document.getElementById("calInput").value);

  if (name && cal) {
    foods.push({ name, calories: cal });
    render();
  }
}

// 🏃 ADD EXERCISE
function addExercise() {
  const name = document.getElementById("exInput").value;
  const min = Number(document.getElementById("minInput").value);

  if (name && min) {
    exercises.push({ name, minutes: min, burned: min * 9 });
    render();
  }
}

// 💪 ADD HABIT
function addHabit() {
  const name = document.getElementById("habitInput").value;

  if (name) {
    habits.push({ name, days: 0 });
    render();
  }
}

// 📊 RENDER (React replacement)
function render() {
  const calories = foods.reduce((s, f) => s + f.calories, 0);
  const burned = exercises.reduce((s, e) => s + e.burned, 0);
  const habitCount = habits.reduce((s, h) => s + h.days, 0);

  document.getElementById("calories").innerText = calories;
  document.getElementById("burned").innerText = burned;
  document.getElementById("habits").innerText = habitCount;

  document.getElementById("foodList").innerHTML =
    foods.map(f => `<li>${f.name} - ${f.calories}</li>`).join("");

  document.getElementById("exList").innerHTML =
    exercises.map(e => `<li>${e.name} - ${e.minutes} мин</li>`).join("");

  document.getElementById("habitList").innerHTML =
    habits.map(h => `<li>${h.name} (${h.days} дни)</li>`).join("");
}