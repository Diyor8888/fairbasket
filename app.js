const MEALS = {breakfast:"Завтрак", lunch:"Обед", dinner:"Ужин"};
const money = n => Math.round(n).toLocaleString("ru-RU") + " сум";
const dishCost = d => Object.entries(d[1])
  .reduce((s,[k,g]) => s + P[k][1] * g / P[k][2], 0);

// Меню на 7 дней и список покупок целыми упаковками
function build(pools, people) {
  const week = [], need = {};
  for (let day = 0; day < 7; day++) {
    const menu = {};
    for (const m in MEALS) {
      const dish = pools[m][day % pools[m].length];
      menu[m] = dish;
      for (const [k,g] of Object.entries(dish[1])) need[k] = (need[k] || 0) + g * people;
    }
    week.push(menu);
  }
  let total = 0;
  const list = Object.entries(need).map(([k,g]) => {
    const packs = Math.ceil(g / P[k][2]);
    total += packs * P[k][1];
    return [P[k][0], packs, packs * P[k][1]];
  });
  return {week, need, list, total};
}

// Пока не укладываемся в бюджет, убираем самые дорогие блюда
function plan(budget, people) {
  const pools = {};
  for (const m in D) pools[m] = [...D[m]].sort((a,b) => dishCost(a) - dishCost(b));
  let r = build(pools, people);
  while (r.total > budget) {
    const m = Object.keys(pools)
      .filter(x => pools[x].length > 2)
      .sort((a,b) => dishCost(pools[b].at(-1)) - dishCost(pools[a].at(-1)))[0];
    if (!m) break;
    pools[m].pop();
    r = build(pools, people);
  }
  return r;
}

document.getElementById("go").onclick = () => {
  const val = id => Math.max(0, Number(document.getElementById(id).value) || 0);
  const budget = val("budget"), adults = Math.floor(val("adults")), kids = Math.floor(val("kids"));
  const out = document.getElementById("result");
  const people = adults + kids * 0.7;
  if (!people) { out.innerHTML = "<section>Укажите, сколько человек будет есть.</section>"; return; }

  const r = plan(budget, people);
  const n = [0,0,0,0];
  for (const [k,g] of Object.entries(r.need))
    for (let i = 0; i < 4; i++) n[i] += P[k][i+3] * g / 100 / people / 7;
  const [kcal,b,j,u] = n.map(Math.round);
  const left = budget - r.total;

  out.innerHTML = `
  <section>
    <h2>${left >= 0 ? "Останется " + money(left) : "Не хватает " + money(-left)}</h2>
    <p>На взрослого в день: ${kcal} ккал, белки ${b} г, жиры ${j} г, углеводы ${u} г</p>
  </section>
  <section>
    ${r.week.map((d,i) => `<h3>День ${i+1}</h3>` +
      Object.keys(MEALS).map(m => `<div>${MEALS[m]}: ${d[m][0]}</div>`).join("")).join("")}
  </section>
  <section>
    <h2>Список покупок</h2>
    <table>${r.list.map(([name,q,c]) => `<tr><td>${name} × ${q}</td><td>${money(c)}</td></tr>`).join("")}</table>
    <p><b>Итого: ${money(r.total)}</b></p>
    <p>Магазины на карте:
      <a href="https://2gis.uz/tashkent/search/Korzinka" target="_blank">Korzinka</a>,
      <a href="https://2gis.uz/tashkent/search/Makro" target="_blank">Makro</a></p>
  </section>`;
};