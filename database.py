"""
Модуль: database.py (Этап 3)
Назначение: SQLite схема для пользователей (users), лекал (patterns), вещей (wardrobe_items)
и сохранённых анализов состава ткани (fabric_analyses).
"""

import hashlib
import sqlite3
from typing import List, Optional, Tuple


class DatabaseManager:
    """Интерфейс доступа к данным SQLite (Этап 3: пользователи, лекала, гардероб и анализы ткани)."""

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
            cur.execute("""
                CREATE TABLE IF NOT EXISTS patterns (
                    pattern_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    garment_type TEXT NOT NULL,
                    size_range TEXT NOT NULL,
                    fabric_consumption REAL NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS wardrobe_items (
                    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    pattern_id INTEGER,
                    title TEXT NOT NULL,
                    category TEXT NOT NULL,
                    season TEXT NOT NULL,
                    color TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
                    FOREIGN KEY (pattern_id) REFERENCES patterns(pattern_id) ON DELETE SET NULL
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS fabric_analyses (
                    analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    merino_pct INTEGER NOT NULL DEFAULT 0,
                    cashmere_pct INTEGER NOT NULL DEFAULT 0,
                    wool_pct INTEGER NOT NULL DEFAULT 0,
                    tweed_pct INTEGER NOT NULL DEFAULT 0,
                    silk_pct INTEGER NOT NULL DEFAULT 0,
                    elastane_pct INTEGER NOT NULL DEFAULT 0,
                    synthetic_pct INTEGER NOT NULL DEFAULT 0,
                    other_pct INTEGER NOT NULL DEFAULT 0,
                    care_recommendation TEXT NOT NULL,
                    wear_notes TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
            """)

            # Безопасная миграция на случай, если таблица wardrobe_items осталась от Этапа 1 без pattern_id
            cur.execute("PRAGMA table_info(wardrobe_items)")
            columns = [col["name"] for col in cur.fetchall()]
            if "pattern_id" not in columns:
                cur.execute(
                    "ALTER TABLE wardrobe_items ADD COLUMN pattern_id INTEGER REFERENCES patterns(pattern_id) ON DELETE SET NULL"
                )

            cur.execute("SELECT user_id FROM users WHERE login = ?", ("Джейсон Стэтхэм",))
            row = cur.fetchone()
            if not row:
                cur.execute(
                    "INSERT INTO users (login, password_hash) VALUES (?, ?)",
                    ("Джейсон Стэтхэм", self.hash_password("1234")),
                )
                demo_uid = cur.lastrowid

                cur.execute(
                    "INSERT INTO patterns (user_id, name, garment_type, size_range, fabric_consumption) VALUES (?, ?, ?, ?, ?)",
                    (demo_uid, "Базовый джемпер", "Джемпер", "48–54", 1.9),
                )
                p1_id = cur.lastrowid

                cur.execute(
                    "INSERT INTO patterns (user_id, name, garment_type, size_range, fabric_consumption) VALUES (?, ?, ?, ?, ?)",
                    (demo_uid, "Пальто прямое", "Пальто", "48–56", 2.8),
                )
                p2_id = cur.lastrowid

                cur.execute(
                    "INSERT INTO wardrobe_items (user_id, pattern_id, title, category, season, color) VALUES (?, ?, ?, ?, ?, ?)",
                    (demo_uid, p1_id, "Свитер из мериноса", "Свитер", "Зима", "Тёмно-зелёный"),
                )
                cur.execute(
                    "INSERT INTO wardrobe_items (user_id, pattern_id, title, category, season, color) VALUES (?, ?, ?, ?, ?, ?)",
                    (demo_uid, p2_id, "Пальто оверсайз", "Пальто", "Осень", "Чёрный"),
                )
            else:
                demo_uid = row["user_id"]
                cur.execute("SELECT COUNT(*) AS cnt FROM patterns WHERE user_id = ?", (demo_uid,))
                if cur.fetchone()["cnt"] == 0:
                    cur.execute(
                        "INSERT INTO patterns (user_id, name, garment_type, size_range, fabric_consumption) VALUES (?, ?, ?, ?, ?)",
                        (demo_uid, "Базовый джемпер", "Джемпер", "48–54", 1.9),
                    )
                    p1_id = cur.lastrowid
                    cur.execute(
                        "INSERT INTO patterns (user_id, name, garment_type, size_range, fabric_consumption) VALUES (?, ?, ?, ?, ?)",
                        (demo_uid, "Пальто прямое", "Пальто", "48–56", 2.8),
                    )
                    p2_id = cur.lastrowid
                    cur.execute(
                        "UPDATE wardrobe_items SET pattern_id = ? WHERE user_id = ? AND title = ?",
                        (p1_id, demo_uid, "Свитер из мериноса"),
                    )
                    cur.execute(
                        "UPDATE wardrobe_items SET pattern_id = ? WHERE user_id = ? AND title = ?",
                        (p2_id, demo_uid, "Пальто оверсайз"),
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

    # --- CRUD: База вещей с привязкой к лекалам ---
    def get_wardrobe_items(self, user_id: int) -> List[sqlite3.Row]:
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT w.item_id, w.title, w.category, w.season, w.color, w.pattern_id,
                       COALESCE(p.name, '—') AS pattern_name
                FROM wardrobe_items w
                LEFT JOIN patterns p ON w.pattern_id = p.pattern_id
                WHERE w.user_id = ?
                ORDER BY w.item_id DESC
            """, (user_id,))
            return cur.fetchall()

    def add_wardrobe_item(
        self, user_id: int, title: str, category: str, season: str, color: str, pattern_id: Optional[int] = None
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO wardrobe_items (user_id, pattern_id, title, category, season, color) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, pattern_id, title, category, season, color),
            )
            conn.commit()

    def update_wardrobe_item(
        self, item_id: int, title: str, category: str, season: str, color: str, pattern_id: Optional[int] = None
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE wardrobe_items SET title = ?, category = ?, season = ?, color = ?, pattern_id = ? WHERE item_id = ?",
                (title, category, season, color, pattern_id, item_id),
            )
            conn.commit()

    def delete_wardrobe_item(self, item_id: int) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM wardrobe_items WHERE item_id = ?", (item_id,))
            conn.commit()

    # --- CRUD: База лекал (Этап 2) ---
    def get_patterns(self, user_id: int) -> List[sqlite3.Row]:
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT pattern_id, name, garment_type, size_range, fabric_consumption FROM patterns WHERE user_id = ? ORDER BY pattern_id DESC",
                (user_id,),
            )
            return cur.fetchall()

    def add_pattern(
        self, user_id: int, name: str, garment_type: str, size_range: str, fabric_consumption: float
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO patterns (user_id, name, garment_type, size_range, fabric_consumption) VALUES (?, ?, ?, ?, ?)",
                (user_id, name, garment_type, size_range, fabric_consumption),
            )
            conn.commit()

    def update_pattern(
        self, pattern_id: int, name: str, garment_type: str, size_range: str, fabric_consumption: float
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE patterns SET name = ?, garment_type = ?, size_range = ?, fabric_consumption = ? WHERE pattern_id = ?",
                (name, garment_type, size_range, fabric_consumption, pattern_id),
            )
            conn.commit()

    def delete_pattern(self, pattern_id: int) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM patterns WHERE pattern_id = ?", (pattern_id,))
            conn.commit()

    # --- CRUD: Анализатор состава ткани (Этап 3) ---
    def get_fabric_analyses(self, user_id: int) -> List[sqlite3.Row]:
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT analysis_id, user_id, merino_pct, cashmere_pct, wool_pct, tweed_pct,
                       silk_pct, elastane_pct, synthetic_pct, other_pct,
                       care_recommendation, wear_notes, created_at
                FROM fabric_analyses
                WHERE user_id = ?
                ORDER BY analysis_id DESC
                """,
                (user_id,),
            )
            return cur.fetchall()

    def add_fabric_analysis(
        self,
        user_id: int,
        fibers: dict,
        care_recommendation: str,
        wear_notes: str,
    ) -> int:
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO fabric_analyses (
                    user_id, merino_pct, cashmere_pct, wool_pct, tweed_pct,
                    silk_pct, elastane_pct, synthetic_pct, other_pct,
                    care_recommendation, wear_notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    int(fibers.get("merino", 0)),
                    int(fibers.get("cashmere", 0)),
                    int(fibers.get("wool", 0)),
                    int(fibers.get("tweed", 0)),
                    int(fibers.get("silk", 0)),
                    int(fibers.get("elastane", 0)),
                    int(fibers.get("synthetic", 0)),
                    int(fibers.get("other", 0)),
                    care_recommendation.strip(),
                    wear_notes.strip(),
                ),
            )
            conn.commit()
            return int(cur.lastrowid)

    def delete_fabric_analysis(self, analysis_id: int) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM fabric_analyses WHERE analysis_id = ?", (analysis_id,))
            conn.commit()