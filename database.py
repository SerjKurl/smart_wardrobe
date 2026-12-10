"""
Модуль: database.py (Этап 1 — Участник 1)
Назначение: Инициализация SQLite для авторизации (users) и базы вещей (wardrobe_items).
"""

import hashlib
import sqlite3
from typing import List, Optional, Tuple


class DatabaseManager:
    """Интерфейс доступа к данным SQLite (Этап 1: пользователи и гардероб)."""

    def __init__(self, db_path: str = "smart_wardrobe.db") -> None:
        self.db_path = db_path
        self.init_db()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    @staticmethod
    def hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def init_db(self) -> None:
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    login TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL
                );
            """)

            cur.execute("SELECT user_id FROM users WHERE login = ?", ("Джейсон Стэтхэм",))
            if not cur.fetchone():
                cur.execute(
                    "INSERT INTO users (login, password_hash) VALUES (?, ?)",
                    ("Джейсон Стэтхэм", self.hash_password("1234")),
                )
                demo_uid = cur.lastrowid

                cur.execute(
                    "INSERT INTO wardrobe_items (user_id, title, category, season, color) VALUES (?, ?, ?, ?, ?)",
                    (demo_uid, "Свитер из мериноса", "Свитер", "Зима", "Тёмно-зелёный"),
                )
                cur.execute(
                    "INSERT INTO wardrobe_items (user_id, title, category, season, color) VALUES (?, ?, ?, ?, ?)",
                    (demo_uid, "Пальто оверсайз", "Пальто", "Осень", "Чёрный"),
                )
            conn.commit()

    def authenticate_user(self, login: str, password: str) -> Optional[sqlite3.Row]:
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT user_id, login FROM users WHERE login = ? AND password_hash = ?",
                (login.strip(), self.hash_password(password.strip())),
            )
            return cur.fetchone()

    def register_user(self, login: str, password: str) -> Tuple[Optional[int], Optional[str]]:
        login_clean = login.strip()
        if not login_clean or not password.strip():
            return None, "Логин и пароль не могут быть пустыми"
        try:
            with self.connect() as conn:
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO users (login, password_hash) VALUES (?, ?)",
                    (login_clean, self.hash_password(password.strip())),
                )
                conn.commit()
                return cur.lastrowid, None
        except sqlite3.IntegrityError:
            return None, "Пользователь с таким логином уже существует"
