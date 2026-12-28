import sqlite3
import json
from pathlib import Path
from datetime import datetime

DATABASE_PATH = Path("expenses.db")
FILE_PATH = Path("expenses.json")


def connect_database(database_path=DATABASE_PATH):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def validate_date(expense_date):
    try:
        datetime.strptime(expense_date, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def create_table(database_path=DATABASE_PATH):
    try:
        with connect_database(database_path) as connection:
            connection.execute('''
                CREATE TABLE IF NOT EXISTS expenses (
                    expense_id INTEGER PRIMARY KEY,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount INTEGER NOT NULL CHECK(amount > 0),
                    date TEXT NOT NULL
                )
            ''')
            connection.execute('''
                CREATE TABLE IF NOT EXISTS migration_status (
                    migration_name TEXT PRIMARY KEY,
                    completed INTEGER NOT NULL
                )
            ''')
    except sqlite3.Error as error:
        print(f"Database error: {error}")


def migrate_json(database_path=DATABASE_PATH):
    if not FILE_PATH.exists():
        return

    try:
        with FILE_PATH.open("r") as file:
            expenses = json.load(file)

        if not isinstance(expenses, list):
            print("Invalid expense file. Migration skipped.")
            return

        with connect_database(database_path) as connection:
            migration = connection.execute('''
                SELECT completed
                FROM migration_status
                WHERE migration_name = ?
            ''', ("json_migration",)).fetchone()

            if migration and migration["completed"]:
                print("JSON migration already completed.")
                return

            for expense in expenses:
                expense_date = expense.get("date")

                while not expense_date or not validate_date(expense_date):
                    print(f"\nExpense: {expense['description']}")
                    expense_date = input(
                        "Enter expense date (YYYY-MM-DD): "
                    ).strip()

                    if not validate_date(expense_date):
                        print("Please enter a valid date.")

                connection.execute('''
                    INSERT INTO expenses
                    (expense_id, description, category, amount, date)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    expense["expense_id"],
                    expense["description"],
                    expense["category"],
                    expense["amount"],
                    expense_date
                ))

            connection.execute('''
                INSERT OR REPLACE INTO migration_status
                (migration_name, completed)
                VALUES (?, ?)
            ''', ("json_migration", 1))

        print("\nJSON expenses migrated successfully.")

    except (OSError, json.JSONDecodeError, sqlite3.Error, KeyError) as error:
        print(f"Migration error: {error}")

def initialize_database(database_path=DATABASE_PATH, migrate=False):
    create_table(database_path)

    if migrate:
        migrate_json(database_path)


def add_expense(expense, database_path=DATABASE_PATH):
    try:
        with connect_database(database_path) as connection:
            connection.execute('''
                INSERT INTO expenses
                (description, category, amount, date)
                VALUES (?, ?, ?, ?)
            ''', (
                expense["description"],
                expense["category"],
                expense["amount"],
                expense["date"]
            ))

        return True

    except sqlite3.Error as error:
        print(f"Database error: {error}")
        return False


def list_expenses(database_path=DATABASE_PATH):
    try:
        with connect_database(database_path) as connection:
            expenses = connection.execute('''
                SELECT * FROM expenses
                ORDER BY expense_id
            ''').fetchall()

        return [dict(expense) for expense in expenses]

    except sqlite3.Error as error:
        print(f"Database error: {error}")
        return []


def delete_expense(expense_id, database_path=DATABASE_PATH):
    try:
        with connect_database(database_path) as connection:
            cursor = connection.execute(
                "DELETE FROM expenses WHERE expense_id = ?",
                (expense_id,)
            )

            return cursor.rowcount > 0

    except sqlite3.Error as error:
        print(f"Database error: {error}")
        return False


def calculate_total(database_path=DATABASE_PATH, month=None):
    try:
        with connect_database(database_path) as connection:

            if month is None:
                result = connection.execute(
                    "SELECT SUM(amount) FROM expenses"
                ).fetchone()
            else:
                result = connection.execute('''
                    SELECT SUM(amount)
                    FROM expenses
                    WHERE substr(date, 1, 7) = ?
                ''', (month,)).fetchone()

        return result[0] or 0

    except sqlite3.Error as error:
        print(f"Database error: {error}")
        return 0


def monthly_category_totals(month, database_path=DATABASE_PATH):
    try:
        with connect_database(database_path) as connection:
            expenses = connection.execute('''
                SELECT category, SUM(amount) AS total
                FROM expenses
                WHERE substr(date, 1, 7) = ?
                GROUP BY category
                ORDER BY category
            ''', (month,)).fetchall()

        return [dict(expense) for expense in expenses]

    except sqlite3.Error as error:
        print(f"Database error: {error}")
        return []
