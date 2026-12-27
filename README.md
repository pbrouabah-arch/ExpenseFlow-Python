# ExpenseFlow – Personal Expense Tracker

A portfolio-ready command-line expense manager built with Python 3 and SQLite. It supports validated expense entry, category filtering, totals, deletion, CSV export, persistent storage, and application logging. It uses only the Python standard library.

## Features
- Add expenses with amount, category, description, and optional date.
- List all expenses or filter by category.
- Calculate total spending.
- Delete an expense by ID.
- Export records to CSV for spreadsheet analysis.
- SQLite persistence, parameterized SQL, validation, custom exceptions, and log file.
- Automated unit tests using `unittest` and temporary databases.

## Requirements
- Python 3.9 or newer (no third-party packages required).

## Setup
```bash
git clone https://github.com/pbrouabah-arch/expenseflow.git
cd expenseflow
```
Run commands from the project root:
```bash
python main.py --help
python main.py add 25.50 Food "Lunch with friends"
python main.py add 12 Transport "Bus ticket" --date 2026-12-27
python main.py list
python main.py list --category Food
python main.py total
python main.py delete 1
python main.py export --output reports/expenses.csv
```
On Windows, use `py` instead of `python` if that is how Python is configured.

## Project structure
```text
expenseflow/
├── main.py                    # Application entry point
├── README.md                  # Documentation and architecture
├── requirements.txt           # No external dependencies
├── .gitignore
├── src/expenseflow/
│   ├── __init__.py
│   ├── database.py             # SQLite connection and schema
│   ├── services.py             # Business rules, validation, CSV export
│   └── cli.py                  # Argument parsing and user interface
└── tests/
    └── test_services.py        # Automated unit tests
```

## Architecture
The application follows a small layered architecture:
1. **CLI layer (`cli.py`)** parses commands and displays results.
2. **Service layer (`services.py`)** validates inputs and implements expense operations.
3. **Persistence layer (`database.py`)** creates the SQLite schema and manages transactions.

The layers are separated so that the business logic can be tested independently from the command-line interface. SQL statements use placeholders to avoid unsafe string interpolation. Database transactions are committed on success and rolled back on SQLite errors.

## Database schema
Table: `expenses`

| Column | Type | Constraints / purpose |
|---|---|---|
| `id` | INTEGER | Primary key, auto-increment |
| `amount` | REAL | Required, must be greater than zero |
| `category` | TEXT | Required expense category |
| `description` | TEXT | Required description |
| `expense_date` | TEXT | Required ISO date (`YYYY-MM-DD`) |
| `created_at` | TEXT | Creation timestamp, defaults to current timestamp |

The database is created automatically at `data/expenses.db` on first use. The `data/` directory and database are excluded from Git so personal transaction data is not published.

## Error handling and logging
Invalid values raise clear custom exceptions (`ValidationError`, `ExpenseError`) and are displayed as user-friendly CLI messages. SQLite failures roll back the active transaction. Activity and unexpected errors are written to `expenseflow.log`.

## Run tests
```bash
python -m unittest discover -s tests -v
```
The test suite checks adding and totaling expenses, category filtering, validation, deletion, and CSV export. Tests use temporary databases and do not modify real user data.

## Demo checklist (60–90 seconds)
1. Run `python main.py --help` to show available commands.
2. Add two sample expenses.
3. Run `python main.py list` and `python main.py total`.
4. Filter by category and export a CSV.
5. Run the unit tests and show all tests passing.

## Future improvements
A graphical interface, monthly budgets, charts, recurring expenses, and user authentication could be added in future versions.

## License
MIT
