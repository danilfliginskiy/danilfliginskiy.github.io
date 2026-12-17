#!/usr/bin/env python3
"""Static site generator for «Буджак». Run from the project root:  python tools/build.py
Writes index.html, rooms.html, about.html, gallery.html, contacts.html and rooms/<slug>.html."""
import os, glob, html, json, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PHONE_RAW, PHONE = "+79269009285", "+7 926 900-92-85"
EMAIL = "gdbudgak@gmail.com"
ADDRESS = "с. Криница, ул. Коган, г. о. Геленджик"
MAPS = "https://yandex.ru/maps/org/budzhak/98562941388/"
SITE = "Гостевой дом «Буджак»"

# ------------------------------------------------------------------ data
SEASONS = [("1–31 мая", "may"), ("1–14 июня", "j1"), ("15–30 июня", "j2"), ("1 июля – 31 августа", "hi"), ("1–13 сентября", "s1"), ("14–30 сентября", "s2")]

def P(may, j1, j2, hi, s1, s2, extra=None, may_meal=False):
    """prices dict; extra = extra-bed price per season"""
    d = [("1–31 мая", may, "без питания" if may_meal else "завтрак включён")] if may else []
    d += [("1–14 июня", j1, "завтрак включён"), ("15–30 июня", j2, "завтрак включён"),
          ("1 июля – 31 августа", hi, "завтрак включён"), ("1–13 сентября", s1, "завтрак включён"),
          ("14–30 сентября", s2, "без питания")]
    return d

ROOMS = [
 dict(slug="dvuhmestnyj-standart", title="Двухместный Standart", short="Двухместный Standart", guests="2 + 1", area="23 м²", floor="2–3 этаж", view="Море, балкон",
      lead="Однокомнатный номер с двуспальной кроватью и балконом, с которого видно море.",
      text=["Двухместный однокомнатный номер с двуспальной кроватью. По договорённости можно добавить дополнительное место — еврораскладушку.",
            "На балконе столик со стульями и сушилка для белья. Номер расположен на втором и третьем этажах, вид на море."],
      amen=["shower","fridge","kettle","tv","safe","balcony"], towels="3 / 5",
      prices=[("1–14 июня",8000,"завтрак включён","доп. место 1 000 ₽"),("15–30 июня",9000,"завтрак включён","доп. место 1 000 ₽"),("1 июля – 31 августа",12000,"завтрак включён","доп. место 2 000 ₽"),("1–13 сентября",10000,"завтрак включён","доп. место 1 000 ₽"),("14–30 сентября",6000,"без питания","доп. место 1 000 ₽")]),
 dict(slug="dvuhmestnyj-standart-1-etazh", title="Двухместный Standart, 1 этаж", short="Двухместный Standart, 1 этаж", guests="2 + 1", area="21 м²", floor="1 этаж", view="Терраса",
      lead="Номер на первом этаже: сразу на террасу, общая кухня рядом.",
      text=["Двухместный однокомнатный номер с двуспальной кроватью, дополнительное место — раскладушка. Кухня общая и полностью оборудована.",
            "Номер на первом этаже. На террасе столик со стульями и сушилка для белья."],
      amen=["shower","ac","tv","fridge","kettle","safe","kitchen","balcony"], towels="3 / 5",
      prices=[("1–31 мая",4000,"без питания","доп. место 1 000 ₽"),("1–14 июня",8000,"завтрак включён","доп. место 1 000 ₽"),("15–30 июня",9000,"завтрак включён","доп. место 1 000 ₽"),("1 июля – 31 августа",12000,"завтрак включён","доп. место 2 000 ₽"),("1–13 сентября",10000,"завтрак включён","доп. место 1 000 ₽"),("14–30 сентября",6000,"без питания","доп. место 1 000 ₽")]),
 dict(slug="dvuhmestnyj-standart-divan-1-etazh", title="Двухместный Standart с диваном, 1 этаж", short="Двухместный Standart с диваном", guests="2", area="21 м²", floor="1 этаж", view="Балкон",
      lead="Однокомнатный номер с диваном и балконом на первом этаже.",
      text=["Двухместный однокомнатный номер с диваном. Кухня общая, полностью оборудованная.",
            "Номер на первом этаже. На балконе столик со стульями и сушилка для белья."],
      amen=["shower","ac","tv","fridge","kettle","safe","kitchen","balcony"], towels="3 / 5",
      prices=[("1–31 мая",4000,"завтрак включён",""),("1–14 июня",7000,"завтрак включён",""),("15–30 июня",8000,"завтрак включён",""),("1 июля – 31 августа",11000,"завтрак включён",""),("1–13 сентября",9000,"завтрак включён",""),("14–30 сентября",5000,"без питания","")]),
 dict(slug="trehmestnyj-standart-1-etazh", title="Трёхместный Standart, 1 этаж", short="Трёхместный Standart, 1 этаж", guests="3", area="25 м²", floor="1 этаж", view="Балкон",
      lead="Для троих: двуспальная и односпальная кровати, балкон, общая кухня.",
      text=["Трёхместный однокомнатный номер с двуспальной и односпальной кроватями. Кухня общая, полностью оборудованная.",
            "Номер на первом этаже. На балконе столик со стульями и сушилка для белья."],
      amen=["shower","ac","tv","fridge","kettle","safe","kitchen","balcony"], towels="3 / 5",
      prices=[("1–31 мая",6000,"без питания",""),("1–14 июня",10000,"завтрак включён",""),("15–30 июня",11000,"завтрак включён",""),("1 июля – 31 августа",15000,"завтрак включён",""),("1–13 сентября",12000,"завтрак включён",""),("14–30 сентября",8000,"без питания","")]),
 dict(slug="chetyrehmestnyj-standart", title="Четырёхместный Standart", short="Четырёхместный Standart", guests="4", area="30 м²", floor="2–3 этаж", view="Море и лес",
      lead="Просторный номер для семьи: кровать, раскладывающийся диван и балкон с видом на море и лес.",
      text=["Однокомнатный номер. В номере двуспальная кровать и раскладывающийся диван.",
            "Номер на втором и третьем этажах, вид на море и лес. На балконе столик со стульями и сушилка для белья."],
      amen=["shower","ac","tv","fridge","kettle","safe","balcony"], towels="3 / 5",
      prices=[("1–31 мая",7000,"без питания",""),("1–14 июня",11000,"завтрак включён",""),("15–30 июня",14000,"завтрак включён",""),("1 июля – 31 августа",18000,"завтрак включён",""),("1–13 сентября",15000,"завтрак включён",""),("14–30 сентября",11000,"без питания","")]),
 dict(slug="chetyrehmestnyj-family-room", title="Четырёхместный Standart Family room", short="Четырёхместный Family room", guests="4", area="2 комнаты", floor="2–3 этаж", view="Море и лес",
      lead="Двухкомнатный номер с кухней и обеденной группой — как маленькая квартира у моря.",
      text=["Двухкомнатный номер с кухней. В номере двуспальная кровать и раскладывающийся диван. Кухня оборудована всем необходимым — техникой и посудой, есть обеденная группа со столом и стульями.",
            "В каждой комнате кондиционер и телевизор. Номер на втором и третьем этажах; на балконе столик со стульями и сушилка, вид на море и лес."],
      amen=["shower","ac","tv","fridge","safe","kitchen","balcony"], towels="3 / 5",
      prices=[("1–31 мая",8000,"без питания",""),("1–14 июня",15000,"завтрак включён",""),("15–30 июня",17000,"завтрак включён",""),("1 июля – 31 августа",20000,"завтрак включён",""),("1–13 сентября",17000,"завтрак включён",""),("14–30 сентября",13000,"без питания","")]),
 dict(slug="pyatimestnyj-family-room", title="Пятиместный Standart Family room", short="Пятиместный Family room", guests="5", area="2 комнаты", floor="2–3 этаж", view="Лес и море",
      lead="Две комнаты и кухня: отдельная спальня, гостиная и балкон с видом на лес и море.",
      text=["Двухкомнатный номер с кухней: спальня изолирована, гостиная совмещена с кухней. Есть обеденная группа; кухня оборудована техникой и посудой.",
            "Двуспальная кровать и большой раскладывающийся диван. Кондиционер, холодильник, в каждой комнате телевизор, душ и туалет. Номер на втором и третьем этажах; на балконе столик со стульями и сушилка, вид на лес и море."],
      amen=["shower","ac","tv","fridge","kitchen","balcony"], towels="3 / 5",
      prices=[("1–14 июня",16000,"завтрак включён",""),("15–30 июня",18000,"завтрак включён",""),("1 июля – 31 августа",21000,"завтрак включён",""),("1–13 сентября",18000,"завтрак включён",""),("14–30 сентября",14000,"без питания","")]),
 dict(slug="dvuhmestnyj-mansarda", title="Двухместный Standart (мансарда)", short="Двухместный, мансарда", guests="2", area="1 комната", floor="4 этаж", view="Мансардное окно",
      lead="Бюджетный вариант для двоих под самой крышей. Кровати можно сдвинуть в двуспальную.",
      text=["Однокомнатный номер — бюджетный вариант для двух человек. При необходимости кровати трансформируются в двуспальную.",
            "Номер на четвёртом этаже, вид из мансардного окна."],
      amen=["shower","ac","tv","fridge","kettle"], towels="3 / 5",
      prices=[("1–14 июня",6000,"завтрак включён",""),("15–30 июня",7000,"завтрак включён",""),("1 июля – 31 августа",8000,"завтрак включён",""),("1–13 сентября",7000,"завтрак включён",""),("14–30 сентября",4500,"без питания","")]),
 dict(slug="chetyrehmestnyj-mansarda-28", title="Четырёхместный Standart (мансарда), 28 м²", short="Четырёхместный, мансарда 28 м²", guests="4", area="28 м²", floor="4 этаж", view="Мансардное окно",
      lead="Мансарда для семьи: двуспальная кровать и диван.",
      text=["Однокомнатный номер, в нём двуспальная кровать и диван.",
            "Номер на четвёртом этаже, вид из мансардного окна."],
      amen=["shower","ac","fridge","tv","kettle","safe"], towels="3 / 5",
      prices=[("1–14 июня",8000,"завтрак включён",""),("15–30 июня",10000,"завтрак включён",""),("1 июля – 31 августа",14000,"завтрак включён",""),("1–13 сентября",11000,"завтрак включён",""),("14–30 сентября",8000,"без питания","")]),
 dict(slug="chetyrehmestnyj-mansarda-30", title="Четырёхместный Standart (мансарда), 30 м²", short="Четырёхместный, мансарда 30 м²", guests="4", area="30 м²", floor="4 этаж", view="Мансардное окно",
      lead="Однокомнатный семейный номер под крышей: кровать, диван и сейф.",
      text=["Однокомнатный номер для семьи. В номере двуспальная кровать и диван.",
            "Номер на четвёртом этаже, вид из мансардного окна."],
      amen=["shower","fridge","tv","kettle","safe","ac"], towels="3 / 5",
      prices=[("1–14 июня",8000,"завтрак включён",""),("15–30 июня",10000,"завтрак включён",""),("1 июля – 31 августа",14000,"завтрак включён",""),("1–13 сентября",11000,"завтрак включён",""),("14–30 сентября",8000,"без питания","")]),
 dict(slug="pyatimestnyj-mansarda", title="Пятиместный Standart (мансарда)", short="Пятиместный, мансарда", guests="5", area="1 комната", floor="4 этаж", view="Мансардное окно",
      lead="Бюджетный вариант для большой семьи или компании: до пяти человек.",
      text=["Бюджетный вариант для большой семьи или большой компании. Максимальное число гостей — пять человек.",
            "Номер на четвёртом этаже, вид из мансардного окна."],
      amen=["shower","fridge","tv","kettle","safe","ac"], towels="3 / 5",
      prices=[("1–14 июня",9000,"завтрак включён",""),("15–30 июня",11000,"завтрак включён",""),("1 июля – 31 августа",15000,"завтрак включён",""),("1–13 сентября",12000,"завтрак включён",""),("14–30 сентября",9000,"без питания","")]),
 dict(slug="pyatimestnyj-mansarda-2", title="Пятиместный Standart (мансарда), вариант 2", short="Пятиместный, мансарда II", guests="5", area="1 комната", floor="4 этаж", view="Мансардное окно",
      lead="Второй пятиместный номер на мансарде — для большой семьи или компании.",
      text=["Бюджетный вариант для большой семьи или большой компании. Максимальное число гостей — пять человек.",
            "Номер на четвёртом этаже, вид из мансардного окна."],
      amen=["shower","fridge","tv","kettle","safe","ac"], towels="3 / 5",
      prices=[("1–14 июня",9000,"завтрак включён",""),("15–30 июня",11000,"завтрак включён",""),("1 июля – 31 августа",15000,"завтрак включён",""),("1–13 сентября",12000,"завтрак включён",""),("14–30 сентября",9000,"без питания","")]),
]

AMEN = {
 "shower": ("Душ и туалет в номере", '<path d="M6 4a4 4 0 0 1 8 0M10 4v3M6 10v0M10 10v0M14 10v0M7 13v0M11 13v0M5 16v0M9 16v0"/>'),
 "ac": ("Кондиционер", '<path d="M10 3v14M4 6l12 8M4 14l12-8"/>'),
 "tv": ("Телевизор", '<rect x="3" y="5" width="14" height="10" rx="1"/><path d="M7 18h6"/>'),
 "fridge": ("Холодильник", '<rect x="5" y="2" width="10" height="16" rx="1"/><path d="M5 8h10M8 5v1M8 11v2"/>'),
 "kettle": ("Чайник или чайный набор", '<path d="M5 8h9l-1 8H6zM14 10h2a2 2 0 0 1 0 4h-2M8 4c0 1 1 1 1 2"/>'),
 "safe": ("Сейф", '<rect x="3" y="4" width="14" height="12" rx="1"/><circle cx="10" cy="10" r="2.5"/>'),
 "balcony": ("Балкон или терраса", '<path d="M3 9h14M3 9v8M17 9v8M6 9v8M10 9v8M14 9v8M5 9V5h10v4"/>'),
 "kitchen": ("Кухня с посудой и техникой", '<path d="M4 3v6a2 2 0 0 0 4 0V3M6 3v14M14 3c-2 2-2 6 0 8v6"/>'),
}
def amen_icon(k):
    t, p = AMEN[k]
    return f'<li><svg viewBox="0 0 20 20" aria-hidden="true">{p}</svg>{t}</li>'

# ------------------------------------------------------------------ images
def size(p):
    with Image.open(p) as im: return im.size

def room_imgs(slug):
    fs = sorted(glob.glob(f"assets/img/rooms/{slug}/*.jpg"), key=lambda f: int(os.path.basename(f)[:-4]))
    L = [f for f in fs if size(f)[0] >= size(f)[1]]
    P_ = [f for f in fs if f not in L]
    return L + P_            # landscape first so the cover is wide

for r in ROOMS:
    r["imgs"] = room_imgs(r["slug"])
    r["cover"] = r["imgs"][0]
    r["from"] = min(p[1] for p in r["prices"])

def money(n): return f"{n:,}".replace(",", "\u00a0") + "\u00a0₽"
def esc(s): return html.escape(s, quote=True)

# gallery wall (thumbs generated once)
def lum(f):
    with Image.open(f) as im: return sum(im.convert("L").resize((16, 16)).getdata()) / 256
os.makedirs("assets/img/place/t", exist_ok=True)
PLACE = sorted(glob.glob("assets/img/place/p*.jpg"))
PLACE = [f for f in PLACE if size(f)[0] >= 800 or size(f)[1] >= 800]
good = [f for f in PLACE if lum(f) > 75]
terr = [f for f in good if int(os.path.basename(f)[1:4]) < 88]
falls = [f for f in good if int(os.path.basename(f)[1:4]) >= 88]
def pick(lst, n):
    step = max(1, len(lst) / n); return [lst[int(i * step)] for i in range(min(n, len(lst)))]
WALL = pick(terr, 30) + pick(falls, 8)
for f in WALL:
    t = "assets/img/place/t/" + os.path.basename(f)
    if not os.path.exists(t):
        with Image.open(f) as im:
            im = im.convert("RGB"); im.thumbnail((720, 960)); im.save(t, quality=74, optimize=True, progressive=True)

# ------------------------------------------------------------------ chunks
ARR = '<svg class="arr" viewBox="0 0 22 10" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><path d="M0 5h20M16 1l4 4-4 4"/></svg>'

MARK = '''<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true">
<g class="sun"><circle cx="24" cy="16" r="6"/><path d="M24 4v2M12 16h2M34 16h2M15.5 7.5l1.4 1.4M32.5 7.5l-1.4 1.4"/></g>
<g class="wave"><path d="M6 30c3-3 6-3 9 0s6 3 9 0 6-3 9 0 6 3 9 0"/><path d="M6 37c3-3 6-3 9 0s6 3 9 0 6-3 9 0 6 3 9 0"/><path d="M10 43c3-2 5-2 7 0s5 2 7 0 5-2 7 0 5 2 7 0"/></g></svg>'''

FAV = "data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%232f2b27'/%3E%3Ccircle cx='32' cy='24' r='9' fill='%23efc9a2'/%3E%3Cpath d='M10 42c6-5 11-5 17 0s11 5 17 0 8-4 10-2' stroke='%23f6efe4' stroke-width='3' fill='none' stroke-linecap='round'/%3E%3C/svg%3E"

def _i(p): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
ICO_CAL = _i('<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/>')
ICO_USER = _i('<circle cx="9" cy="8" r="3.5"/><path d="M3 20c0-4 3-6 6-6s6 2 6 6M16 5a3.5 3.5 0 0 1 0 7M18 14c2 1 3 3 3 6"/>')
_RAIL = [("index.html", "Главная", '<path d="M4 11l8-7 8 7v9H4zM10 20v-6h4v6"/>'),
         ("rooms.html", "Номера", '<path d="M3 18V7M3 14h18v4M21 14v-2a3 3 0 0 0-3-3h-7v5M7 11.5a1.5 1.5 0 1 0 .01 0"/>'),
         ("about.html", "Об отеле", '<path d="M5 19c0-8 5-14 14-14 0 9-6 14-14 14zM5 19c3-4 6-7 10-9"/>'),
         ("gallery.html", "Галерея", '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 4 4 3-3 4 4"/>'),
         ("contacts.html", "Контакты", '<path d="M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>'),
         ("contacts.html#book", "Бронирование", '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4M9 15l2 2 4-4"/>')]
RAIL = '<nav class="rail" aria-label="Быстрые ссылки">' + "".join(f'<a href="{h}" data-tip="{t}" aria-label="{t}"{" aria-current=\"page\"" if h == "index.html" else ""}>{_i(p)}</a>' for h, t, p in _RAIL) + '</nav>'

NAV = [("index.html", "Главная"), ("rooms.html", "Номера"), ("about.html", "Об отеле"), ("gallery.html", "Галерея"), ("contacts.html", "Контакты")]

def head(title, desc, base, img=None, cur=""):
    return f'''<!doctype html>
<html lang="ru" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#e9dfd0">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
{f'<meta property="og:image" content="{base}{img}">' if img else ''}
<link rel="icon" href="{FAV}">
<link rel="preload" href="{base}assets/fonts/CormorantGaramond-normal-600-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{base}assets/fonts/Jost-normal-300-600-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/css/site.css">
<script>document.documentElement.classList.replace('no-js','js')</script>
</head>
<body>
<a class="skip" href="#main">К содержимому</a>
'''

def header(base, cur, solid=False):
    links = "".join(f'<a href="{base}{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a>' for h, t in NAV)
    return f'''<header class="header"{' data-solid="1"' if solid else ''}>
<div class="wrap">
<a class="brand" href="{base}index.html" aria-label="Гостевой дом «Буджак» — на главную">{MARK}<span><b>Буджак</b><small>Гостевой дом</small></span></a>
<nav class="nav" id="nav" aria-label="Основное"><div class="nav__pill">{links}</div>
<div class="nav__act"><a class="circle" href="tel:{PHONE_RAW}" aria-label="Позвонить {PHONE}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A15 15 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg></a><a class="btn" href="{base}contacts.html#book">Забронировать {ARR}</a></div></nav>
<button class="burger" aria-expanded="false" aria-controls="nav" aria-label="Открыть меню"><i></i><i></i><i></i></button>
</div></header>
'''

def footer(base):
    return f'''<footer class="footer">
<div class="wrap">
<div class="footer__grid">
<div class="brand-col"><a class="brand" href="{base}index.html">{MARK}<span><b>Буджак</b><small>Гостевой дом</small></span></a>
<p>Тихий курортный посёлок Криница под Геленджиком. Отдых для семей с детьми любого возраста.</p></div>
<div><h4>Разделы</h4><ul>{"".join(f'<li><a href="{base}{h}">{t}</a></li>' for h, t in NAV)}</ul></div>
<div><h4>Номера</h4><ul><li><a href="{base}rooms.html">Все 12 номеров</a></li><li><a href="{base}rooms/chetyrehmestnyj-family-room.html">Family room</a></li><li><a href="{base}rooms/dvuhmestnyj-mansarda.html">Мансарды</a></li></ul></div>
<div><h4>Связаться</h4><ul><li><a href="tel:{PHONE_RAW}">{PHONE}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>{ADDRESS}</li></ul></div>
</div>
<div class="footer__bottom"><span>© {SITE}, Криница</span><span>Фото: гостевой дом «Буджак»; вид на побережье Геленджика — Наталья Филатова, Wikimedia Commons, CC BY 3.0</span></div>
</div></footer>
<script src="{base}assets/js/site.js" defer></script>
<script src="{base}assets/js/motion.js" defer></script>
</body></html>
'''

def cta(base, text="Ваш отдых в Кринице начинается здесь"):
    return f'''<section class="cta"><div class="wrap"><h2>{text}</h2><a class="btn" href="{base}contacts.html#book">Забронировать номер {ARR}</a></div></section>'''

def room_card(r, base):
    href = f'{base}rooms/{r["slug"]}.html'
    w, h = size(r["cover"])
    return f'''<a class="card" href="{href}">
<div class="card__img"><img src="{base}{r["cover"]}" width="{w}" height="{h}" loading="lazy" alt="{esc(r["title"])} — гостевой дом «Буджак»"><span class="card__tag">{r["floor"]}</span></div>
<div class="card__body"><h3>{r["short"]}</h3>
<div class="card__meta"><span>{r["guests"]} гост.</span><span>{r["area"]}</span><span>{r["view"]}</span></div>
<div class="card__foot"><span class="price"><small>от</small>{money(r["from"])}</span><span class="link">Подробнее {ARR}</span></div></div></a>'''

def rv(text, tag="h2", cls=""):
    return f'<{tag} class="rv {cls}"><span>{text}</span></{tag}>'

_dot = '<svg viewBox="0 0 24 24"><circle cx="12" cy="9" r="4"/><path d="M3 18c3-2 6-2 9 0s6 2 9 0"/></svg>'
MARQ = '<div class="marq__track">' + _dot.join(f'<span>{w}</span>' for w in ["Море <i>рядом</i>", "Подогреваемый бассейн", "Завтрак <i>включён</i>", "Лестница здоровья", "Закаты над <i>открытой водой</i>", "Водопады Куаго"]) + _dot + '</div>'

# ------------------------------------------------------------------ pages
OUT = {}

# ---- home
def home():
    feats = [
        ("Море рядом", "Пляж с лестницей здоровья", '<path d="M4 24c3-3 6-3 9 0s6 3 9 0 6-3 9 0M4 30c3-3 6-3 9 0s6 3 9 0 6-3 9 0"/><circle cx="20" cy="11" r="4"/><path d="M20 3v2M10 11h2M28 11h2"/>'),
        ("Подогреваемый бассейн", "Во дворе гостевого дома", '<path d="M10 6v18M22 6v18M10 12h12M10 18h12M4 30c3-3 6-3 9 0s6 3 9 0 6-3 9 0"/>'),
        ("Завтрак включён", "В стоимость летом", '<path d="M6 14h20v6a8 8 0 0 1-8 8h-4a8 8 0 0 1-8-8zM26 16h2a3 3 0 0 1 0 6h-2M12 5c0 2 2 2 2 4M18 5c0 2 2 2 2 4"/>'),
        ("Для семей с детьми", "Детская площадка во дворе", '<path d="M5 18l11-9 11 9M8 16v11h16V16M13 27v-7h6v7"/>'),
    ]
    strip = "".join(f'<li style="--i:{i}"><svg viewBox="0 0 34 34" aria-hidden="true">{p}</svg><span><b style="font-weight:500">{a}</b><br><span style="color:var(--muted);font-size:13px">{b}</span></span></li>' for i, (a, b, p) in enumerate(feats))
    feat_rooms = [r for r in ROOMS if r["slug"] in ("dvuhmestnyj-standart", "chetyrehmestnyj-standart", "chetyrehmestnyj-family-room", "dvuhmestnyj-mansarda")]
    split_img = next(r for r in ROOMS if r["slug"] == "chetyrehmestnyj-standart")["imgs"][0]
    sw, sh = size(split_img)
    s = head(f"{SITE} — Криница, Геленджик: номера у моря, бассейн, завтрак",
             "Гостевой дом «Буджак» в посёлке Криница под Геленджиком: 12 номеров с балконами и видом на море, подогреваемый бассейн, завтрак включён летом.", "", "assets/img/place/p019.jpg", "index.html")
    s += header("", "index.html")
    s += f'''<main id="main">
<section class="hero">
<div class="hero__img"><img src="assets/img/place/p019.jpg" width="1280" height="960" alt="Побережье у посёлка Криница: море, зелёные холмы и небо" fetchpriority="high"></div>
{RAIL}
<div class="hero__in"><div class="hero__body">
<h1 data-enter style="--i:1">Тихий берег <em>у самого моря</em></h1>
<p class="lead" data-enter style="--i:2">Гостевой дом в Кринице под Геленджиком: балконы с видом на море, подогреваемый бассейн и тропа к пляжу.</p>
<div class="hero__actions" data-enter style="--i:3"><a class="btn" href="rooms.html">Выбрать номер {ARR}</a></div>
</div></div>
<div class="dock">
<a class="gcard" href="rooms/chetyrehmestnyj-standart.html" data-enter style="--i:4"><span class="gcard__img"><img src="{split_img}" width="{sw}" height="{sh}" alt="Четырёхместный номер Standart"></span><span><h3>Standart на четверых</h3><p>Балкон с видом на море и лес</p></span><span class="go">{ARR}</span></a>
<form class="search" action="contacts.html" method="get" data-search data-enter style="--i:5" aria-label="Поиск номера по датам">
<div class="search__row">
<div class="search__f"><label for="s-from">{ICO_CAL}Заезд</label><input id="s-from" name="from" type="date" required></div>
<div class="search__f"><label for="s-to">{ICO_CAL}Выезд</label><input id="s-to" name="to" type="date" required></div>
<div class="search__f"><label for="s-g">{ICO_USER}Гостей</label><select id="s-g" name="guests"><option>1</option><option selected>2</option><option>3</option><option>4</option><option>5</option></select></div>
</div>
<button class="btn" type="submit">Найти номер {ARR}</button>
</form>
<a class="gcard" href="gallery.html" data-enter style="--i:6"><span class="gcard__img"><img src="assets/img/place/p052.jpg" width="1280" height="960" alt="Двор и зона отдыха гостевого дома"></span><span><h3>Двор и бассейн</h3><p>Подогреваемый бассейн и мангал</p></span><span class="go">{ARR}</span></a>
</div>
</section>
<section class="strip" aria-label="Преимущества"><div class="wrap"><ul>{strip}</ul></div></section>

<section class="split">
<div class="split__text">
<span class="eyebrow">Наши номера</span>
{rv("Уют в гармонии<br>с морем")}
<p>От бюджетных мансард до двухкомнатных Family room с кухней. Во всех номерах есть душ, туалет, холодильник и телевизор, в большинстве — балкон.</p>
<a class="btn btn--ghost" href="rooms.html">Все номера {ARR}</a>
</div>
<div class="split__media clip"><img src="{split_img}" width="{sw}" height="{sh}" loading="lazy" alt="Четырёхместный номер Standart в гостевом доме «Буджак»"></div>
</section>

<section class="section">
<div class="wrap">
<div class="section__head">{rv("Поселок, где слышно море")}<p>Криница — тихий посёлок между Беттой и Береговым. Здесь удобно гулять с детьми и никуда не спешить.</p></div>
<div class="trio">
<a class="tile" href="about.html"><div class="tile__img"><img src="assets/img/place/sea1.jpg" width="2000" height="1500" loading="lazy" alt="Побережье и Геленджикская бухта"></div><h3>Море и пляж</h3><p>Галечный пляж с участками песка. Спуск — по «лестнице здоровья» среди деревьев.</p><span class="link">Подробнее {ARR}</span></a>
<a class="tile" href="gallery.html"><div class="tile__img"><img src="assets/img/place/p052.jpg" width="1280" height="960" loading="lazy" alt="Двор и зона отдыха гостевого дома"></div><h3>Двор и бассейн</h3><p>Подогреваемый бассейн, место для отдыха, мангал и детская площадка.</p><span class="link">Смотреть фото {ARR}</span></a>
<a class="tile" href="gallery.html#falls"><div class="tile__img"><img src="assets/img/place/p090.jpg" width="960" height="1280" loading="lazy" style="object-position:50% 35%" alt="Водопады рядом с Криницей"></div><h3>Водопады рядом</h3><p>Куаго и Гебиусские водопады — прогулка на полдня для всей семьи.</p><span class="link">Смотреть фото {ARR}</span></a>
</div></div></section>

<section class="statement" aria-labelledby="st-h">
<div class="wrap">
<span class="eyebrow" id="st-h">Как мы живём</span>
<p class="big">Столовая и магазины в пяти минутах пешком. К морю — по тенистой лестнице здоровья. Вечером — закаты над открытой водой.</p>
<div class="statement__facts"><div><b>5–7 мин</b><span>пешком до столовой, магазинов и остановки</span></div><div><b>14:00</b><span>заезд, выезд — до 12:00</span></div><div><b>от 3 суток</b><span>минимальный срок проживания</span></div></div>
</div></section>

<section class="section section--sand">
<div class="wrap">
<div class="section__head">{rv("Номера на любой бюджет")}<a class="link" href="rooms.html">Все 12 номеров {ARR}</a></div>
<div class="rooms rooms--4">{"".join(room_card(r, "") for r in feat_rooms)}</div>
</div></section>

<div class="marq" aria-hidden="true">{MARQ}{MARQ}</div>
<div class="pano"><img src="assets/img/place/sea2.jpg" width="2000" height="440" loading="lazy" alt="Побережье между Дивноморским и Джанхотом"></div>
{cta("")}
</main>
'''
    s += footer("")
    return s
OUT["index.html"] = home()

# ---- rooms list
def rooms_page():
    s = head(f"Номера — {SITE}", "12 номеров в гостевом доме «Буджак»: от двухместных мансард до двухкомнатных Family room с кухней. Цены на 2026 год.", "", None, "rooms.html")
    s += header("", "rooms.html", solid=True)
    s += f'''<main id="main">
<section class="room-top"><div class="wrap">
<nav class="crumbs" aria-label="Хлебные крошки"><a href="index.html">Главная</a><span>/</span><span>Номера</span></nav>
<div class="section__head">{rv("Номера гостевого дома", "h1")}<p>Завтрак включён в летний период. Ранний заезд и поздний выезд — по наличию, 50% стоимости номера.</p></div>
</div></section>
<section class="section" style="padding-top:12px"><div class="wrap"><div class="rooms">{"".join(room_card(r, "") for r in ROOMS)}</div></div></section>
{cta("")}
</main>
'''
    return s + footer("")
OUT["rooms.html"] = rooms_page()

# ---- room page
def booking_form(r, base):
    return f'''<form data-book data-room="{esc(r["title"])}" class="booking" aria-label="Заявка на бронирование">
<div><span class="eyebrow" style="margin-bottom:10px">Стоимость за номер в сутки</span><span class="price"><small>от</small>{money(r["from"])}</span></div>
<ul class="facts">
<li><span>Гостей</span><span>{r["guests"]}</span></li><li><span>Площадь</span><span>{r["area"]}</span></li><li><span>Этаж</span><span>{r["floor"]}</span></li><li><span>Вид</span><span>{r["view"]}</span></li><li><span>Смена белья</span><span>{r["towels"]} дн.</span></li>
</ul>
<div class="form-row"><div class="field"><label for="f-from">Заезд</label><input id="f-from" name="from" type="date" required></div><div class="field"><label for="f-to">Выезд</label><input id="f-to" name="to" type="date" required></div></div>
<div class="form-row"><div class="field"><label for="f-name">Имя</label><input id="f-name" name="name" autocomplete="name" required></div><div class="field"><label for="f-phone">Телефон</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></div></div>
<input type="hidden" name="guests" value="{esc(r["guests"])}">
<button class="btn" type="submit">Отправить заявку {ARR}</button>
<p class="form-note">Или позвоните: <a href="tel:{PHONE_RAW}" style="text-decoration:underline">{PHONE}</a>. Предоплата — стоимость первых суток.</p>
</form>'''

def room_page(r):
    base = "../"
    imgs = r["imgs"]
    thumbs = "".join(f'<button type="button" data-full="{base}{f}" data-alt="{esc(r["title"])}, фото {i+1}" aria-label="Фото {i+1} из {len(imgs)}" aria-current="{"true" if i == 0 else "false"}"><img src="{base}{f}" loading="lazy" alt=""></button>' for i, f in enumerate(imgs))
    mw, mh = size(imgs[0])
    rows = "".join(f'<tr><th scope="row">{a}</th><td>{money(b)}<small>{c}{" · " + d if d else ""}</small></td></tr>' for a, b, c, d in r["prices"])
    others = [x for x in ROOMS if x["slug"] != r["slug"] and x["guests"][0] == r["guests"][0]][:3]
    for x in ROOMS:
        if len(others) >= 3: break
        if x["slug"] != r["slug"] and x not in others: others.append(x)
    s = head(f'{r["title"]} — {SITE}, Криница', f'{r["title"]}: {r["lead"]} Цены на 2026 год от {money(r["from"]).replace(chr(160), " ")}.', base, r["cover"], "rooms.html")
    s += header(base, "rooms.html", solid=True)
    s += f'''<main id="main">
<section class="room-top"><div class="wrap">
<nav class="crumbs" aria-label="Хлебные крошки"><a href="{base}index.html">Главная</a><span>/</span><a href="{base}rooms.html">Номера</a><span>/</span><span>{r["short"]}</span></nav>
<div class="room-head">{rv(r["title"], "h1")}<p class="lead">{r["lead"]}</p></div>
<div class="room-layout">
<div class="gallery" data-gallery>
<div class="gallery__main"><img src="{base}{imgs[0]}" width="{mw}" height="{mh}" alt="{esc(r["title"])}, фото 1" fetchpriority="high">
<div class="gallery__nav"><button type="button" data-prev aria-label="Предыдущее фото"><svg viewBox="0 0 18 18"><path d="M11 3 5 9l6 6"/></svg></button><button type="button" data-next aria-label="Следующее фото"><svg viewBox="0 0 18 18"><path d="m7 3 6 6-6 6"/></svg></button></div></div>
<div class="thumbs">{thumbs}</div>
</div>
{booking_form(r, base)}
</div>
<div class="room-body">
<div><h2>О номере</h2>{"".join(f"<p>{t}</p>" for t in r["text"])}</div>
<div><h2>В номере</h2><ul class="amen">{"".join(amen_icon(k) for k in r["amen"])}</ul></div>
<div style="grid-column:1/-1"><h2>Цены на 2026 год</h2><table class="ptable"><caption class="sr">Стоимость номера за сутки по периодам</caption><tbody>{rows}</tbody></table></div>
</div>
</div></section>
<section class="section"><div class="wrap">
<div class="section__head">{rv("Другие номера")}<a class="link" href="{base}rooms.html">Все номера {ARR}</a></div>
<div class="rooms">{"".join(room_card(x, base) for x in others)}</div></div></section>
{cta(base)}
</main>
'''
    return s + footer(base)
for r in ROOMS:
    OUT[f'rooms/{r["slug"]}.html'] = room_page(r)

# ---- about
def about():
    have = ["Бесплатная парковка", "Подогреваемый бассейн", "Прачечная (платно)", "Место для отдыха", "Интернет в номерах", "Детская площадка", "Кафе", "Мангал", "Кухня"]
    rules = ["Заезд с 14:00, выезд до 12:00", "Принимаем с детьми любого возраста", "Проживание с животными запрещено", "Курение — в специально отведённых местах", "Тихие часы с 23:00 до 07:00", "Заселение минимум на 3 суток, меньший срок — по договорённости", "Ежедневная уборка номеров", "Завтраки включены в стоимость летом", "Предоплата — стоимость первых суток", "Отмена без штрафа за 14 дней до заезда, позже — штраф в размере первой ночи", "Ранний заезд и поздний выезд — по наличию мест, 50% стоимости номера"]
    s = head(f"Об отеле — {SITE}, Криница", "Гостевой дом «Буджак» в Кринице: бассейн, парковка, детская площадка, правила проживания и как добраться из Геленджика.", "", None, "about.html")
    s += header("", "about.html")
    s += f'''<main id="main">
<section class="hero hero--page"><div class="hero__img"><img src="assets/img/place/sea1.jpg" alt="" width="2000" height="1500"></div>
<div class="hero__in"><div class="hero__body"><span class="eyebrow" data-enter style="--i:0">Об отеле</span><h1 data-enter style="--i:1">Семейный отдых <em>в тихой Кринице</em></h1><p class="lead" data-enter style="--i:2">Гостевой дом рассчитан на семьи с детьми любого возраста.</p></div></div></section>
<section class="section"><div class="wrap"><div class="cols">
<article><h3>Криница</h3><p>Тихий курортный посёлок недалеко от Геленджика, между Беттой и Береговым. Море открытое, закаты потрясающие.</p></article>
<article><h3>Пляж</h3><p>Галечный, местами с песком — подойдёт для размеренного отдыха с детьми. К морю ведёт «лестница здоровья» среди тенистых деревьев.</p></article>
<article><h3>В шаговой доступности</h3><p>За 5–7 минут пешком — столовая, продуктовые магазины и остановка общественного транспорта.</p></article>
</div></div></section>
<section class="section section--sand"><div class="wrap">
<div class="section__head">{rv("Что у нас есть")}</div>
<ul class="amen" style="grid-template-columns:repeat(3,1fr)">{"".join(f'<li><svg viewBox="0 0 20 20" aria-hidden="true"><path d="m4 10 4 4 8-8"/></svg>{h}</li>' for h in have)}</ul>
</div></section>
<section class="section"><div class="wrap">
<div class="section__head">{rv("Правила проживания")}</div>
<ul class="rules">{"".join(f"<li>{x}</li>" for x in rules)}</ul></div></section>
<section class="section section--sand"><div class="wrap">
<div class="section__head">{rv("Как добраться")}</div>
<div class="cols">
<article><h3>На поезде</h3><p>До Новороссийска или Горячего Ключа, дальше — на автомобиле или такси.</p></article>
<article><h3>На самолёте</h3><p>Аэропорты Геленджика или Краснодара.</p></article>
<article><h3>На автомобиле</h3><p>По трассе М4 на Краснодар, через Горячий Ключ и Пшаду в Криницу. Парковка бесплатная.</p></article>
</div></div></section>
{cta("")}
</main>
<style>@media(max-width:900px){{.amen[style]{{grid-template-columns:1fr 1fr!important}}}}@media(max-width:520px){{.amen[style]{{grid-template-columns:1fr!important}}}}</style>
'''
    return s + footer("")
OUT["about.html"] = about()

# ---- gallery
def gallery():
    def wall(files):
        return "".join(f'<button type="button" data-full="{f}" aria-label="Открыть фото"><img src="assets/img/place/t/{os.path.basename(f)}" loading="lazy" alt="Гостевой дом «Буджак» и окрестности"></button>' for f in files)
    s = head(f"Галерея — {SITE}", "Фотографии гостевого дома «Буджак»: двор, бассейн, зона отдыха, море и водопады рядом с Криницей.", "", None, "gallery.html")
    s += header("", "gallery.html", solid=True)
    s += f'''<main id="main">
<section class="room-top"><div class="wrap">
<nav class="crumbs" aria-label="Хлебные крошки"><a href="index.html">Главная</a><span>/</span><span>Галерея</span></nav>
<div class="section__head">{rv("Галерея", "h1")}<p>Двор, зона отдыха и окрестности. Нажмите на фото, чтобы открыть крупнее.</p></div>
<div class="wall">{wall(WALL[:len(WALL)-8])}</div>
</div></section>
<section class="section" id="falls"><div class="wrap">
<div class="section__head">{rv("Водопады рядом")}<p>Куаго и Гебиусские водопады — недалеко от Криницы.</p></div>
<div class="wall">{wall(WALL[-8:])}</div></div></section>
{cta("")}
</main>
'''
    return s + footer("")
OUT["gallery.html"] = gallery()

# ---- contacts
def contacts():
    opts = "".join(f'<option>{esc(r["title"])}</option>' for r in ROOMS)
    s = head(f"Контакты и бронирование — {SITE}", "Телефон, почта и адрес гостевого дома «Буджак» в Кринице. Заявка на бронирование за минуту.", "", None, "contacts.html")
    s += header("", "contacts.html", solid=True)
    s += f'''<main id="main">
<section class="room-top"><div class="wrap">
<nav class="crumbs" aria-label="Хлебные крошки"><a href="index.html">Главная</a><span>/</span><span>Контакты</span></nav>
<div class="section__head">{rv("Контакты", "h1")}<p>Бронь и свободные номера уточняйте по телефону. Предоплата — стоимость первых суток.</p></div>
<div class="contact-grid">
<dl class="contact-list">
<div><dt>Телефон</dt><dd><a href="tel:{PHONE_RAW}">{PHONE}</a></dd></div>
<div><dt>Почта</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
<div><dt>Адрес</dt><dd>{ADDRESS}</dd></div>
<div><a class="btn btn--ghost" href="{MAPS}" target="_blank" rel="noopener">Построить маршрут {ARR}</a></div>
</dl>
<iframe class="map" title="Гостевой дом «Буджак» на карте" loading="lazy" src="https://yandex.ru/map-widget/v1/org/budzhak/98562941388/?z=16"></iframe>
</div></div></section>
<section class="section section--sand" id="book"><div class="wrap">
<div class="section__head">{rv("Заявка на бронирование")}<p>Заполните форму — откроется письмо с вашей заявкой. Мы ответим и подтвердим наличие номера.</p></div>
<form data-book class="booking" style="position:static;max-width:760px" aria-label="Заявка на бронирование">
<div class="field"><label for="c-room">Номер</label><select id="c-room" name="room">{opts}</select></div>
<div class="form-row"><div class="field"><label for="c-from">Заезд</label><input id="c-from" name="from" type="date" required></div><div class="field"><label for="c-to">Выезд</label><input id="c-to" name="to" type="date" required></div></div>
<div class="form-row"><div class="field"><label for="c-name">Имя</label><input id="c-name" name="name" autocomplete="name" required></div><div class="field"><label for="c-phone">Телефон</label><input id="c-phone" name="phone" type="tel" autocomplete="tel" required></div></div>
<div class="form-row"><div class="field"><label for="c-guests">Гостей</label><input id="c-guests" name="guests" type="number" min="1" max="5" value="2"></div></div>
<div class="field"><label for="c-msg">Комментарий</label><textarea id="c-msg" name="msg"></textarea></div>
<button class="btn" type="submit" style="justify-self:start">Отправить заявку {ARR}</button>
<p class="form-note">Заселение — минимум на 3 суток. Бесплатная отмена за 14 дней до заезда.</p>
</form></div></section>
</main>
'''
    return s + footer("")
OUT["contacts.html"] = contacts()

# ------------------------------------------------------------------ write
os.makedirs("rooms", exist_ok=True)
for p, c in OUT.items():
    with open(p, "w", encoding="utf8", newline="\n") as f: f.write(c)
print("wrote", len(OUT), "pages")
