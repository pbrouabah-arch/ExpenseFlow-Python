"""Command-line interface for ExpenseFlow."""
import argparse
import logging
from .services import add_expense, list_expenses, total_spending, delete_expense, export_csv, ExpenseError


def build_parser():
    parser = argparse.ArgumentParser(description="ExpenseFlow - Personal Expense Tracker")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="Add a new expense")
    add.add_argument("amount", type=float)
    add.add_argument("category")
    add.add_argument("description")
    add.add_argument("--date", dest="expense_date", help="Date in YYYY-MM-DD format")
    show = sub.add_parser("list", help="List expenses")
    show.add_argument("--category")
    sub.add_parser("total", help="Show total spending")
    remove = sub.add_parser("delete", help="Delete an expense by ID")
    remove.add_argument("id", type=int)
    export = sub.add_parser("export", help="Export expenses to CSV")
    export.add_argument("--output", default="expenses_export.csv")
    return parser


def main(argv=None):
    logging.basicConfig(filename="expenseflow.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    args = build_parser().parse_args(argv)
    try:
        if args.command == "add":
            expense_id = add_expense(args.amount, args.category, args.description, args.expense_date)
            print(f"Expense added successfully. ID: {expense_id}")
        elif args.command == "list":
            rows = list_expenses(args.category)
            if not rows:
                print("No expenses found.")
            for item in rows:
                print(f"#{item['id']} | {item['expense_date']} | {item['category']} | {item['description']} | {item['amount']:.2f}")
        elif args.command == "total":
            print(f"Total spending: {total_spending():.2f}")
        elif args.command == "delete":
            delete_expense(args.id)
            print(f"Expense {args.id} deleted.")
        elif args.command == "export":
            print(f"CSV exported to: {export_csv(args.output)}")
    except ExpenseError as exc:
        print(f"Error: {exc}")
        return 1
    except (OSError, RuntimeError) as exc:
        logging.exception("Unexpected application error")
        print(f"Application error: {exc}")
        return 1
    return 0
