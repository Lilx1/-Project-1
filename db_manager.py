import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FOLDER = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_FOLDER, "finance.db")

def connect():
    os.makedirs(DB_FOLDER, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL CHECK(type IN ('Доход', 'Расход')),
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT DEFAULT ''
            )
        """)

def add_transaction(transaction_type, amount, category, transaction_date, description=""):
    with connect() as connection:
        connection.execute(
            "INSERT INTO transactions (type, amount, category, date, description) VALUES (?, ?, ?, ?, ?)",
            (transaction_type, amount, category, transaction_date, description)
        )

def get_transactions():
    with connect() as connection:
        return connection.execute(
            "SELECT id, type, amount, category, date, description FROM transactions ORDER BY date DESC, id DESC"
        ).fetchall()

def delete_transaction(transaction_id):
    with connect() as connection:
        cursor = connection.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
        return cursor.rowcount > 0

def update_transaction(transaction_id, transaction_type, amount, category, transaction_date, description=""):
    with connect() as connection:
        cursor = connection.execute("""
            UPDATE transactions SET type=?, amount=?, category=?, date=?, description=? WHERE id=?
        """, (transaction_type, amount, category, transaction_date, description, transaction_id))
        return cursor.rowcount > 0

def get_balance():
    with connect() as connection:
        income, expenses = connection.execute("""
            SELECT COALESCE(SUM(CASE WHEN type='Доход' THEN amount ELSE 0 END), 0),
                   COALESCE(SUM(CASE WHEN type='Расход' THEN amount ELSE 0 END), 0)
            FROM transactions
        """).fetchone()
    return income, expenses, income - expenses

def get_monthly_summary():
    with connect() as connection:
        return connection.execute("""
            SELECT substr(date, 1, 7),
                   SUM(CASE WHEN type='Доход' THEN amount ELSE 0 END),
                   SUM(CASE WHEN type='Расход' THEN amount ELSE 0 END)
            FROM transactions GROUP BY substr(date, 1, 7) ORDER BY substr(date, 1, 7)
        """).fetchall()

def get_category_summary():
    with connect() as connection:
        return connection.execute("""
            SELECT category, SUM(amount) FROM transactions
            WHERE type='Расход' GROUP BY category ORDER BY SUM(amount) DESC
        """).fetchall()
