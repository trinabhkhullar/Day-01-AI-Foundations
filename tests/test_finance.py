"""Independent expectations. Never build these from the generated reports."""
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "FinAssist-AI/app.py"
fin = runpy.run_path(str(APP))


class FinAssistTests(unittest.TestCase):
    def test_core_cases_still_present(self):
        rows = {row[0]: row[2] for row in fin["run"]()}
        # Protect the published examples even if someone refreshes both CSV files.
        answers = (
            "1.50x", "1.00", "Income", "Undefined", "Human review required",
            "80.00", "Needs review", "Missing input", "-10.00%", "Invalid input",
            "Invalid input", "Expense", "Refund", "Internal transfer", "Undefined",
            "Invalid input", "1.50x", "Missing input", "Undefined", "16.00%",
            "Invalid input", "Invalid input",
        )
        for i, expected in enumerate(answers, 1):
            code = f"F{i:02d}"
            self.assertEqual(rows.get(code), expected, code)

    def test_transaction_direction_and_ambiguity(self):
        for description, direction, label in (
            ("Vendor  payment", "debit", "Expense"),
            ("Consulting fee", "credit", "Income"),
            ("Returned purchase", "credit", "Refund"),
            ("Transfer to own savings account", "debit", "Internal transfer"),
            ("Transfer to own savings account", "credit", "Needs review"),
            ("Returned purchase", "debit", "Needs review"),
            ("Unidentified bank credit", "credit", "Needs review"),
            ("Salary reversal", "credit", "Needs review"),
            ("Salary", "", "Needs review"),
        ):
            with self.subTest(description=description, direction=direction):
                self.assertEqual(fin["evaluate"]("classify", description, direction), label)

    def test_fresh_inputs(self):
        for task, a, b, expected in (
            ("current_ratio", "345.60", "288", "1.20x"),
            ("working_capital", "345.60", "288", "57.60"),
            ("profit", "9", "10", "-1.00"),
            ("profit", "1.001", "1", "0.001"),
            ("profit", "1.0000001", "1", "0.0000001"),
            ("working_capital", "1", "1.001", "-0.001"),
            ("working_capital", "-0", "0", "0.00"),
            ("profit_margin", "30", "120", "25.00%"),
            ("debt_to_equity", "12", "6", "2.00x"),
            ("debt_to_equity", "12", "-6", "Invalid input"),
            ("current_ratio", "-0", "100", "0.00x"),
            ("profit_margin", "-0", "100", "0.00%"),
            ("current_ratio", None, "6", "Missing input"),
            ("current_ratio", "1_._0", "2", "Invalid input"),
            ("current_ratio", "100", "1e-1000000", "Invalid input"),
            ("classify", "Unknown", "credit", "Needs review"),
            ("classify", " salary ", "CREDIT", "Income"),
        ):
            with self.subTest(task=task, a=a, b=b):
                self.assertEqual(fin["evaluate"](task, a, b), expected)
        self.assertEqual(list(fin["run"]("F07")), [["F07", "Needs review", "Needs review", "PASS"]])


if __name__ == "__main__":
    unittest.main()
