"""Business logic and validation for expenses."""
from datetime import date
import csv
import logging
from pathlib import Path
from .database import DEFAULT_DB, get_connection, initialize_database

logger = logging.getLogger(__name__)


class ExpenseError(Exception):
    """Base exception for expected application errors."""


class ValidationError(ExpenseError):
    """Raised when user input is invalid."""


def add_expense(amount, category, description, expense_date=None, db_path=DEFAULT_DB):
    try:
        amount = round(float(amount), 2)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Amount must be a valid number.") from exc
    if amount <= 0:
        raise ValidationError("Amount must be greater than zero.")
    category = str(category).strip().title()
    description = str(description).strip()
    if not category or not description:
        raise ValidationError("Category and description are required.")
    expense_date = expense_date or date.today().isoformat()
    try:
        date.fromisoformat(expense_date)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Date must use YYYY-MM-DD format.") from exc
    initialize_database(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "INSERT INTO expenses (amount, category, description, expense_date) VALUES (?, ?, ?, ?)",
            (amount, category, description, expense_date),
        )
        expense_id = cursor.lastrowid
    logger.info("Added expense id=%s amount=%.2f category=%s", expense_id, amount, category)
    return expense_id


def list_expenses(category=None, db_path=DEFAULT_DB):
    initialize_database(db_path)
    with get_connection(db_path) as conn:
        if category:
            rows = conn.execute(
                "SELECT * FROM expenses WHERE lower(category)=lower(?) ORDER BY expense_date DESC, id DESC",
                (category.strip(),),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM expenses ORDER BY expense_date DESC, id DESC").fetchall()
    return [dict(row) for row in rows]


def total_spending(db_path=DEFAULT_DB):
    initialize_database(db_path)
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT COALESCE(SUM(amount), 0) AS total FROM expenses").fetchone()
    return round(row["total"], 2)


def delete_expense(expense_id, db_path=DEFAULT_DB):
    try:
        expense_id = int(expense_id)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Expense ID must be an integer.") from exc
    initialize_database(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    if cursor.rowcount == 0:
        raise ExpenseError(f"No expense found with ID {expense_id}.")
    logger.info("Deleted expense id=%s", expense_id)


def export_csv(output_path="expenses_export.csv", db_path=DEFAULT_DB):
    rows = list_expenses(db_path=db_path)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["id", "amount", "category", "description", "expense_date", "created_at"]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    logger.info("Exported %s expenses to %s", len(rows), path)
    return path
