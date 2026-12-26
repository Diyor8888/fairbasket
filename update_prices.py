import json, urllib.request

BASE = "https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_{}.json"

# ключ: (файл, название в stat.uz, граммы за эту цену, подпись)
# 3780 это базары Ташкента, 1329 это магазины
ITEMS = {
    "rice": (3780, "Рис", 1000, "Рис"),
    "bread": (3780, "Хлеб пшеничный из муки 1-го сорта", 1000, "Хлеб"),
    "beef": (3780, "Говядина", 1000, "Говядина"),
    "chicken": (3780, "Мясо птицы", 1000, "Курица"),
    "milk": (3780, "Молоко свежее (1 литр)", 1000, "Молоко"),
    "egg": (3780, "Яйца (10 штук)", 600, "Яйца, 10 шт."),
    "oil": (3780, "Масло подсолнечное (1 литр)", 1000, "Масло подсолнечное"),
    "potato": (3780, "Картофель", 1000, "Картофель"),
    "carrot": (3780, "Морковь", 1000, "Морковь"),
    "onion": (3780, "Лук репчатый", 1000, "Лук"),
    "cabbage": (3780, "Капуста", 1000, "Капуста"),
    "mash": (1329, "Маш", 1000, "Маш"),
    "sugar": (1329, "Сахар песок", 1000, "Сахар"),
}

# Дополнительные блюда только из этих продуктов (граммы на взрослого)
EXTRA = {
    "breakfast": [
        ["Омлет с молоком", {"egg": 120, "milk": 80, "oil": 5, "bread": 100}],
        ["Картофельное пюре с молоком", {"potato": 300, "milk": 100, "oil": 10, "bread": 60}],
        ["Яйца с картошкой", {"egg": 60, "potato": 200, "oil": 10, "bread": 80}],
    ],
    "lunch": [
        ["Шурпа с курицей", {"chicken": 90, "potato": 250, "carrot": 80, "onion": 50, "bread": 100}],
        ["Машкичири", {"mash": 60, "rice": 60, "carrot": 50, "onion": 40, "oil": 20, "bread": 60}],
        ["Рисовый суп с курицей", {"chicken": 80, "rice": 50, "potato": 150, "carrot": 40, "onion": 30, "bread": 100}],
    ],
    "dinner": [
        ["Капуста с курицей", {"cabbage": 250, "chicken": 90, "carrot": 50, "onion": 40, "oil": 10, "bread": 80}],
        ["Овощное рагу", {"potato": 250, "cabbage": 150, "carrot": 80, "onion": 50, "oil": 20, "bread": 80}],
    ],
}

def load(number):
    request = urllib.request.Request(BASE.format(number), headers={"User-Agent": "FairBasket"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return {row["Klassifikator_ru"]: row for row in json.load(response)[0]["data"]}

data = {number: load(number) for number in (3780, 1329)}
lines, months = [], []

for key, (number, name, grams, label) in ITEMS.items():
    row = data[number][name]
    month = max(k for k, v in row.items() if "-M" in k and v)
    months.append(month)
    place = "базар" if number == 3780 else "магазины"
    lines.append(f'P.{key}.splice(0, 3, "{label} ({place}, {month})", {round(row[month])}, {grams});')

# КБЖУ для целой курицы и свежего молока
lines.append("P.chicken.splice(3, 4, 190, 18, 13, 0);")
lines.append("P.milk.splice(3, 4, 60, 3, 3, 5);")

# Добавляем блюда и убираем те, где есть продукт без официальной цены
lines.append(f"for (const [m, list] of Object.entries({json.dumps(EXTRA, ensure_ascii=False)})) D[m].push(...list);")
lines.append(f"for (const m in D) D[m] = D[m].filter(d => Object.keys(d[1]).every(k => {json.dumps(list(ITEMS))}.includes(k)));")

lines.append('document.querySelector("main").insertAdjacentHTML("beforeend", '
             '\'<p>Средние цены: <a href="https://stat.uz">stat.uz</a> (CC BY 4.0), '
             f'данные до {max(months)}. В конкретном магазине цена может отличаться.</p>\');')

with open("prices.js", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")