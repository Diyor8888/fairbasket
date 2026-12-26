import json, urllib.request

URL = "https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_3780.json"
# ключ: (название в stat.uz, граммы за эту цену, подпись на сайте)
ITEMS = {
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

request = urllib.request.Request(URL, headers={"User-Agent": "FairBasket"})
with urllib.request.urlopen(request, timeout=60) as response:
    rows = json.load(response)[0]["data"]
by_name = {row["Klassifikator_ru"]: row for row in rows}

lines, months = [], []
for key, (name, grams, label) in ITEMS.items():
    row = by_name[name]
    month = max(k for k, v in row.items() if "-M" in k and v)
    months.append(month)
    lines.append(f'P.{key}.splice(0, 3, "{label} (базар, {month})", {round(row[month])}, {grams});')

lines.append('document.querySelector("main").insertAdjacentHTML("beforeend", '
             '\'<p>Цены базаров: <a href="https://stat.uz">stat.uz</a> (CC BY 4.0), '
             f'данные до {max(months)}. Остальные цены примерные.</p>\');')

with open("prices.js", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

with open("index.html", encoding="utf-8") as f:
    html = f.read()
if "prices.js" not in html:
    tag = '<script src="data.js"></script>'
    html = html.replace(tag, tag + '\n<script src="prices.js"></script>')
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)