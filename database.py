"""Работа с базой данных SQLite."""

import sqlite3
import os

from config import DB_FILE, BRANCHES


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
            password TEXT NOT NULL
        )
    """)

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
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (branch_id) REFERENCES branches(id)
        )
    """)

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

    conn.commit()
    conn.close()


# ── Пользователи ────────────────────────────────────────

def find_user(email):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def create_user(name, email, password, phone="", birth_date=""):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO users (name, email, phone, birth_date, password) VALUES (?, ?, ?, ?, ?)",
                     (name, email, phone, birth_date, password))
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


# ── Бронирования ────────────────────────────────────────

def create_booking(user_id, branch_id, branch_name, date, time, duration, tariff,
                   people_count, adults_count, total_price):
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO bookings
           (user_id, branch_id, branch_name, date, time, duration, tariff,
            people_count, adults_count, total_price)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, branch_id, branch_name, date, time, duration, tariff,
         people_count, adults_count, total_price),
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
