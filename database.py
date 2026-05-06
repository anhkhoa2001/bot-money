from __future__ import annotations

import sqlite3
import logging
from typing import Any

logger = logging.getLogger(__name__)

DB_SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    amount INTEGER NOT NULL,
    description TEXT,
    category TEXT NOT NULL DEFAULT 'Khác',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_expenses_user_month ON expenses(user_id, created_at);
"""


def init_db(db_path: str = "expense.db") -> None:
    conn = sqlite3.connect(db_path)
    conn.executescript(DB_SCHEMA)
    conn.commit()
    conn.close()
    logger.info("Database initialized at %s", db_path)


def insert_expense(db_path: str, user_id: str, amount: int, description: str, category: str) -> int:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO expenses (user_id, amount, description, category) VALUES (?, ?, ?, ?)",
        (user_id, amount, description, category),
    )
    expense_id = cursor.lastrowid
    conn.commit()
    conn.close()
    logger.info("Inserted expense id=%d for user=%s", expense_id, user_id)
    return expense_id


def get_monthly_expenses(db_path: str, user_id: str, year: int, month: int) -> list[dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, user_id, amount, description, category, created_at
        FROM expenses
        WHERE user_id = ?
          AND strftime('%Y', created_at) = ?
          AND strftime('%m', created_at) = ?
        ORDER BY created_at DESC
        """,
        (user_id, str(year), f"{month:02d}"),
    )
    rows = cursor.fetchall()
    conn.close()
    logger.info("Found %d expenses for user=%s %d-%02d", len(rows), user_id, year, month)
    return [dict(row) for row in rows]


def clear_monthly_expenses(db_path: str, user_id: str, year: int, month: int) -> int:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        DELETE FROM expenses
        WHERE user_id = ?
          AND strftime('%Y', created_at) = ?
          AND strftime('%m', created_at) = ?
        """,
        (user_id, str(year), f"{month:02d}"),
    )
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    logger.info("Cleared %d expenses for user=%s %d-%02d", deleted, user_id, year, month)
    return deleted