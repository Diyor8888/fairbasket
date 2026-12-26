const MEALS = {breakfast:"Завтрак", lunch:"Обед", dinner:"Ужин"};
const money = n => Math.round(n).toLocaleString("ru-RU") + " сум";
const dishCost = d => Object.entries(d[1])
  .reduce((s,[k,g]) => s + P[k][1] * g / P[k][2], 0);
const out = document.getElementById("result");
let week = [], people = 0, budget = 0;

// Список покупок целыми упаковками
function shop() {
  const need = {};
  for (const day of week)
    for (const m in MEALS)
      for (const [k,g] of Object.entries(day[m][1])) need[k] = (need[k] || 0) + g * people;
  let total = 0;
  const list = Object.entries(need).map(([k,g]) => {
    const packs = Math.ceil(g / P[k][2]);
    total += packs * P[k][1];
    return [P[k][0], packs, packs * P[k][1]];
  });
  return {need, list, total};
}

const makeWeek = pools => Array.from({length:7}, (_, i) =>
  Object.fromEntries(Object.keys(MEALS).map(m => [m, pools[m][i % pools[m].length]])));

// Пока не укладываемся в бюджет, убираем самые дорогие блюда
function plan() {
  const pools = {};
  for (const m in D) pools[m] = [...D[m]].sort((a,b) => dishCost(a) - dishCost(b));
  week = makeWeek(pools);
  while (shop().total > budget) {
    const m = Object.keys(pools)
      .filter(x => pools[x].length > 3)
      .sort((a,b) => dishCost(pools[b].at(-1)) - dishCost(pools[a].at(-1)))[0];
    if (!m) break;
    pools[m].pop();
    week = makeWeek(pools);
  }
}

function render() {
  const r = shop();
  const n = [0,0,0,0];
  for (const [k,g] of Object.entries(r.need))
    for (let i = 0; i < 4; i++) n[i] += P[k][i+3] * g / 100 / people / 7;
  const [kcal,b,j,u] = n.map(Math.round);
  const left = budget - r.total;
  const swap = "float:right;border:0;background:none;color:#0c347d;font-weight:600;cursor:pointer";

  out.innerHTML = `
  <section>
    <h2>${left >= 0 ? "Останется " + money(left) : "Не хватает " + money(-left)}</h2>
    <p>На взрослого в день: ${kcal} ккал, белки ${b} г, жиры ${j} г, углеводы ${u} г</p>
  </section>
  <section>
    ${week.map((d,i) => `<h3>День ${i+1}</h3>` + Object.keys(MEALS).map(m =>
      `<div>${MEALS[m]}: ${d[m][0]}
        <button style="${swap}" data-day="${i}" data-meal="${m}">Заменить</button></div>`).join("")).join("")}
  </section>
  <section>
    <h2>Список покупок</h2>
    <table>${r.list.map(([name,q,c]) => `<tr><td>${name} × ${q}</td><td>${money(c)}</td></tr>`).join("")}</table>
    <p><b>Итого: ${money(r.total)}</b></p>
    <p>Магазины на карте:
      <a href="https://2gis.uz/tashkent/search/Korzinka" target="_blank">Korzinka</a>,
      <a href="https://2gis.uz/tashkent/search/Makro" target="_blank">Makro</a></p>
  </section>`;
}

document.getElementById("go").onclick = () => {
  const val = id => Math.max(0, Number(document.getElementById(id).value) || 0);
  budget = val("budget");
  people = val("adults") + val("kids") * 0.7;
  if (!people) { out.innerHTML = "<section>Укажите, сколько человек будет есть.</section>"; return; }
  plan();
  render();
};

// Замена блюда на следующее из базы
out.onclick = e => {
  const {day, meal} = e.target.dataset;
  if (!meal) return;
  const list = D[meal];
  week[day][meal] = list[(list.indexOf(week[day][meal]) + 1) % list.length];
  render();
};