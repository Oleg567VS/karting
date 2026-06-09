"""Работа с базой данных SQLite."""

import sqlite3
import os

from config import DB_FILE, BRANCHES, ADMIN_EMAIL, ADMIN_PASSWORD, ADMIN_NAME, EXTRA_SERVICES


def get_connection():
    """Получить соединение с БД."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Создать таблицы и заполнить филиалы."""
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL DEFAULT '',
            birth_date TEXT NOT NULL DEFAULT '',
            password TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Миграция для старых БД (если таблица уже была без is_admin)
    cols = [r[1] for r in c.execute("PRAGMA table_info(users)").fetchall()]
    if "is_admin" not in cols:
        c.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0")

    c.execute("""
        CREATE TABLE IF NOT EXISTS branches (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            phone TEXT NOT NULL,
            track TEXT NOT NULL,
            speed TEXT NOT NULL,
            hours TEXT NOT NULL,
            map_url TEXT NOT NULL,
            price_ordinary INTEGER NOT NULL,
            price_children INTEGER NOT NULL,
            price_team INTEGER NOT NULL,
            price_adult_accompany INTEGER NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            branch_id INTEGER NOT NULL,
            branch_name TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            duration TEXT NOT NULL,
            tariff TEXT NOT NULL,
            people_count INTEGER NOT NULL DEFAULT 1,
            adults_count INTEGER NOT NULL DEFAULT 0,
            total_price INTEGER NOT NULL DEFAULT 0,
            extras TEXT NOT NULL DEFAULT '[]',
            extras_price INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (branch_id) REFERENCES branches(id)
        )
    """)

    # Миграция для старых БД (если таблица bookings уже была без доп. услуг)
    bcols = [r[1] for r in c.execute("PRAGMA table_info(bookings)").fetchall()]
    if "extras" not in bcols:
        c.execute("ALTER TABLE bookings ADD COLUMN extras TEXT NOT NULL DEFAULT '[]'")
    if "extras_price" not in bcols:
        c.execute("ALTER TABLE bookings ADD COLUMN extras_price INTEGER NOT NULL DEFAULT 0")

    # Доп. услуги (редактируются админом)
    c.execute("""
        CREATE TABLE IF NOT EXISTS extra_services (
            key TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            icon TEXT NOT NULL DEFAULT '',
            mode TEXT NOT NULL DEFAULT 'per_booking',
            price INTEGER NOT NULL DEFAULT 0,
            is_active INTEGER NOT NULL DEFAULT 1
        )
    """)
    # Засеять базовые услуги из config (если новых еще нет)
    for s in EXTRA_SERVICES:
        existing = c.execute("SELECT key FROM extra_services WHERE key = ?", (s["key"],)).fetchone()
        if not existing:
            c.execute(
                "INSERT INTO extra_services (key, name, icon, mode, price, is_active) VALUES (?, ?, ?, ?, ?, 1)",
                (s["key"], s.get("name", s["key"]), s.get("icon", ""), s.get("mode", "per_booking"), int(s.get("price", 0))),
            )
        else:
            # Обновляем метаданные (название/иконка/режим), но цену не трогаем
            c.execute(
                "UPDATE extra_services SET name = ?, icon = ?, mode = ? WHERE key = ?",
                (s.get("name", s["key"]), s.get("icon", ""), s.get("mode", "per_booking"), s["key"]),
            )

    # Заполнить филиалы, если пусто
    c.execute("SELECT COUNT(*) FROM branches")
    if c.fetchone()[0] == 0:
        for b in BRANCHES:
            p = b["prices"]
            c.execute(
                """INSERT INTO branches VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    b["id"], b["name"], b["address"], b["phone"],
                    b["track"], b["speed"], b["hours"], b["map_url"],
                    p["ordinary"], p["children"], p["team"], p["adult_accompany"],
                ),
            )

    # Создать/обновить дефолтного админа
    row = c.execute("SELECT * FROM users WHERE email = ?", (ADMIN_EMAIL,)).fetchone()
    if not row:
        c.execute(
            "INSERT INTO users (name, email, phone, birth_date, password, is_admin) VALUES (?, ?, '', '', ?, 1)",
            (ADMIN_NAME, ADMIN_EMAIL, ADMIN_PASSWORD),
        )
    else:
        c.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (ADMIN_EMAIL,))

    conn.commit()
    conn.close()


# ── Пользователи ────────────────────────────────────────

def find_user(email):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_user_profile(user_id, name, email, phone, birth_date, password=None):
    """Обновить профиль. password=None — пароль не меняется."""
    conn = get_connection()
    try:
        if password:
            conn.execute(
                """UPDATE users SET name = ?, email = ?, phone = ?, birth_date = ?, password = ?
                   WHERE id = ?""",
                (name, email, phone, birth_date, password, user_id),
            )
        else:
            conn.execute(
                """UPDATE users SET name = ?, email = ?, phone = ?, birth_date = ?
                   WHERE id = ?""",
                (name, email, phone, birth_date, user_id),
            )
        conn.commit()
        user = get_user_by_id(user_id)
        return True, user
    except sqlite3.IntegrityError:
        return False, None
    finally:
        conn.close()


def create_user(name, email, password, phone="", birth_date=""):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (name, email, phone, birth_date, password, is_admin) VALUES (?, ?, ?, ?, ?, 0)",
            (name, email, phone, birth_date, password),
        )
        conn.commit()
        user = find_user(email)
        return True, user
    except sqlite3.IntegrityError:
        return False, None
    finally:
        conn.close()


# ── Филиалы ─────────────────────────────────────────────

def get_all_branches():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM branches").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_branch(branch_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM branches WHERE id = ?", (branch_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_branch_prices(branch_id, price_ordinary, price_children, price_team, price_adult_accompany):
    conn = get_connection()
    conn.execute(
        """UPDATE branches
           SET price_ordinary = ?, price_children = ?, price_team = ?, price_adult_accompany = ?
           WHERE id = ?""",
        (price_ordinary, price_children, price_team, price_adult_accompany, branch_id),
    )
    conn.commit()
    conn.close()


def get_extra_services(active_only=True):
    conn = get_connection()
    if active_only:
        rows = conn.execute("SELECT * FROM extra_services WHERE is_active = 1 ORDER BY name").fetchall()
    else:
        rows = conn.execute("SELECT * FROM extra_services ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_extra_service(key, price, is_active):
    conn = get_connection()
    conn.execute(
        "UPDATE extra_services SET price = ?, is_active = ? WHERE key = ?",
        (int(price), 1 if is_active else 0, key),
    )
    conn.commit()
    conn.close()


# ── Бронирования ────────────────────────────────────────

def create_booking(user_id, branch_id, branch_name, date, time, duration, tariff,
                   people_count, adults_count, total_price, extras="[]", extras_price=0):
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO bookings
           (user_id, branch_id, branch_name, date, time, duration, tariff,
            people_count, adults_count, total_price, extras, extras_price)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, branch_id, branch_name, date, time, duration, tariff,
         people_count, adults_count, total_price, extras, extras_price),
    )
    conn.commit()
    bid = cur.lastrowid
    conn.close()
    return bid


def get_user_bookings(user_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM bookings WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def cancel_booking(bid, user_id):
    conn = get_connection()
    cur = conn.execute(
        "DELETE FROM bookings WHERE id = ? AND user_id = ?", (bid, user_id)
    )
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted


def get_booking_counts_for_month(year, month):
    """Количество бронирований по датам (DD.MM.YYYY) за месяц."""
    suffix = f".{int(month):02d}.{int(year)}"
    conn = get_connection()
    rows = conn.execute(
        "SELECT date, COUNT(*) AS cnt FROM bookings WHERE date LIKE ? GROUP BY date",
        (f"%{suffix}",),
    ).fetchall()
    conn.close()
    return {r["date"]: r["cnt"] for r in rows}


def get_branch_bookings_for_date(branch_id, date_str):
    """Бронирования филиала на дату (время и длительность для расчёта занятости)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, time, duration FROM bookings WHERE branch_id = ? AND date = ?",
        (branch_id, date_str),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_bookings_by_date(date_str):
    """Все бронирования на дату с данными пользователя."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT b.*, u.name AS user_name, u.email AS user_email, u.phone AS user_phone
           FROM bookings b
           JOIN users u ON u.id = b.user_id
           WHERE b.date = ?
           ORDER BY b.time, b.id""",
        (date_str,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
