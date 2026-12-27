import tempfile
import unittest
import sys
import gc
import time

from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from expenseflow.services import (
    add_expense,
    list_expenses,
    total_spending,
    delete_expense,
    export_csv,
    ValidationError,
    ExpenseError,
)


class ExpenseFlowTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = Path(self.temp_dir.name) / "test.db"

    def tearDown(self):
        gc.collect()

        for attempt in range(5):
            try:
                self.temp_dir.cleanup()
                break
            except PermissionError:
                if attempt == 4:
                    raise
                time.sleep(0.1)

    def test_add_and_total(self):
        add_expense(12.5, "food", "Lunch", db_path=self.db)
        add_expense(7.5, "transport", "Bus", db_path=self.db)
        self.assertEqual(total_spending(self.db), 20.0)

    def test_category_filter(self):
        add_expense(10, "Food", "Lunch", db_path=self.db)
        add_expense(5, "Books", "Notebook", db_path=self.db)
        self.assertEqual(len(list_expenses("food", self.db)), 1)

    def test_invalid_amount(self):
        with self.assertRaises(ValidationError):
            add_expense(-3, "Food", "Lunch", db_path=self.db)

    def test_delete(self):
        item_id = add_expense(10, "Food", "Lunch", db_path=self.db)
        delete_expense(item_id, self.db)
        self.assertEqual(list_expenses(db_path=self.db), [])
        with self.assertRaises(ExpenseError):
            delete_expense(item_id, self.db)

    def test_csv_export(self):
        add_expense(8, "Food", "Snack", db_path=self.db)
        output = Path(self.temp_dir.name) / "out.csv"
        export_csv(output, self.db)
        self.assertTrue(output.exists())
        self.assertIn("Snack", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()