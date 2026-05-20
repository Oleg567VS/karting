"""Константы, темы оформления и данные филиалов."""

import os

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "karting.db")

# ── Админ (дефолтные учетные данные) ─────────────────────
# Можно поменять перед первым запуском на другом ПК.
ADMIN_EMAIL = "admin@karting.local"
ADMIN_PASSWORD = "admin"
ADMIN_NAME = "Администратор"

# ── Филиалы с ценами по тарифам ─────────────────────────
BRANCHES = [
    {
        "id": 1,
        "name": "Картинг Центр",
        "address": "г. Москва, ул. Центральная, 15",
        "phone": "+7 (495) 123-45-67",
        "track": "Открытая трасса, 1200 м",
        "speed": "До 80 км/ч",
        "hours": "10:00 — 22:00",
        "map_url": "https://yandex.ru/maps/?text=Москва+ул+Центральная+15",
        "prices": {"ordinary": 1500, "children": 1000, "team": 1200, "adult_accompany": 1500},
    },
    {
        "id": 2,
        "name": "Картинг Север",
        "address": "г. Москва, Ленинградский пр-т, 80",
        "phone": "+7 (495) 765-43-21",
        "track": "Крытая трасса, 900 м",
        "speed": "До 70 км/ч",
        "hours": "10:00 — 21:00",
        "map_url": "https://yandex.ru/maps/?text=Москва+Ленинградский+проспект+80",
        "prices": {"ordinary": 1200, "children": 800, "team": 1000, "adult_accompany": 1200},
    },
    {
        "id": 3,
        "name": "Картинг Юг",
        "address": "г. Москва, Варшавское ш., 125",
        "phone": "+7 (495) 111-22-33",
        "track": "Открытая трасса, 1500 м",
        "speed": "До 90 км/ч",
        "hours": "09:00 — 23:00",
        "map_url": "https://yandex.ru/maps/?text=Москва+Варшавское+шоссе+125",
        "prices": {"ordinary": 1800, "children": 1200, "team": 1500, "adult_accompany": 1800},
    },
    {
        "id": 4,
        "name": "Картинг Восток",
        "address": "г. Москва, Щёлковское ш., 55",
        "phone": "+7 (495) 444-55-66",
        "track": "Крытая трасса, 1100 м",
        "speed": "До 75 км/ч",
        "hours": "10:00 — 22:00",
        "map_url": "https://yandex.ru/maps/?text=Москва+Щёлковское+шоссе+55",
        "prices": {"ordinary": 1400, "children": 900, "team": 1100, "adult_accompany": 1400},
    },
]

# ── Тарифы ──────────────────────────────────────────────
TARIFFS = {
    "ordinary": {
        "name": "Обычный",
        "icon": "🏎️",
        "desc": "Индивидуальный заезд до 5 человек",
        "max_people": 5,
    },
    "children": {
        "name": "Детский",
        "icon": "🧒",
        "desc": "Безопасный заезд для детей до 14 лет",
        "max_people": 5,
        "adults_allowed": True,
    },
    "team": {
        "name": "Командный",
        "icon": "👥",
        "desc": "Групповой заезд от 5 человек — гонки с призами!",
        "min_people": 5,
    },
}

# ── Дополнительные услуги ───────────────────────────────
# mode:
# - per_booking: цена за бронь (фикс)
# - per_person: цена за человека (кол-во зависит от тарифа)
# - per_10min: цена за каждые 10 минут (умножается на длительность)
EXTRA_SERVICES = [
    {"key": "instructor", "name": "Инструктор", "icon": "🧑‍🏫", "price": 1200, "mode": "per_booking"},
    {"key": "equipment", "name": "Экипировка", "icon": "🪖", "price": 250, "mode": "per_person"},
    {"key": "photo", "name": "Фото/видео", "icon": "📸", "price": 800, "mode": "per_booking"},
]
