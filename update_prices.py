import json, re, urllib.request

BASE = "https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_{}.json"

def load(number):
    request = urllib.request.Request(BASE.format(number), headers={"User-Agent": "FairBasket"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)[0]["data"]

def latest(row):
    month = max((k for k, v in row.items() if "-M" in k and v), default=None)
    return month, round(row[month]) if month else None

# ключ: (название на базаре, граммы за эту цену, подпись)
BAZAAR = {
    "rice": ("Рис", 1000, "Рис"),
    "bread": ("Хлеб пшеничный из муки 1-го сорта", 1000, "Хлеб"),
    "beef": ("Говядина", 1000, "Говядина"),
    "chicken": ("Мясо птицы", 1000, "Курица"),
    "milk": ("Молоко свежее (1 литр)", 1000, "Молоко"),
    "egg": ("Яйца (10 штук)", 600, "Яйца, 10 шт."),
    "oil": ("Масло подсолнечное (1 литр)", 1000, "Масло подсолнечное"),
    "potato": ("Картофель", 1000, "Картофель"),
    "carrot": ("Морковь", 1000, "Морковь"),
    "onion": ("Лук репчатый", 1000, "Лук"),
    "cabbage": ("Капуста", 1000, "Капуста"),
}
# ключ: (что искать в файле магазинов, подпись, примерная цена и граммы, если не найдено)
SHOPS = {
    "buck": (r"греч", "Гречка", 16000, 1000),
    "pasta": (r"макарон", "Макароны", 10000, 1000),
    "mash": (r"\bмаш\b", "Маш", 20000, 1000),
    "sugar": (r"^сахар\b", "Сахар", 14000, 1000),
    "oats": (r"овсян|геркулес", "Овсянка", 9000, 500),
    "lentil": (r"чечевиц", "Чечевица", 24000, 1000),
    "tomato": (r"томатная паста", "Томатная паста", 9000, 250),
}

lines, months = [], []

def add(key, label, price, grams):
    lines.append(f'P.{key}.splice(0, 3, "{label}", {price}, {grams});')

bazaar = {row["Klassifikator_ru"]: row for row in load(3780)}
for key, (name, grams, label) in BAZAAR.items():
    month, price = latest(bazaar[name])
    months.append(month)
    add(key, f"{label} (базар, {month})", price, grams)

shops = load(1329)
for key, (pattern, label, price, grams) in SHOPS.items():
    for row in shops:
        name = row["Klassifikator_ru"]
        month, value = latest(row)
        # берём только свежие данные за тот же год
        if re.search(pattern, name.lower()) and month and month[:4] == max(months)[:4]:
            print("Найдено:", key, "->", name, value, month)
            add(key, f"{label} (магазины, {month})", value, 1000)
            break
    else:
        print("Не найдено:", key)
        add(key, f"{label} (примерная цена)", price, grams)

# КБЖУ для целой курицы и свежего молока
lines.append("P.chicken.splice(3, 4, 190, 18, 13, 0);")
lines.append("P.milk.splice(3, 4, 60, 3, 3, 5);")
lines.append('document.querySelector("main").insertAdjacentHTML("beforeend", '
             '\'<p>Цены: <a href="https://stat.uz">stat.uz</a> (CC BY 4.0), '
             f'данные до {max(months)}.</p>\');')

with open("prices.js", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")