"""Run the synthetic FinAssist cases or select one with --case ID. No network calls."""
import argparse
import csv
import re
from decimal import Decimal, localcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ["id", "task", "first", "second", "unit", "expected"]
REPORT = ["id", "expected", "actual", "result"]
RATIOS = {"current_ratio", "debt_to_equity", "profit_margin"}
TASKS = RATIOS | {"working_capital", "profit", "decision", "classify"}
LABELS = {
    ("salary", "credit"): "Income",
    ("consulting fee", "credit"): "Income",
    ("vendor payment", "debit"): "Expense",
    ("purchase reversal", "credit"): "Refund",
    ("returned purchase", "credit"): "Refund",
    ("own account", "transfer"): "Internal transfer",
    ("transfer between own accounts", "transfer"): "Internal transfer",
    ("transfer to own savings account", "debit"): "Internal transfer",
}
# Amounts in lakh. Seven decimal places correspond to one paisa.
AMOUNT = re.compile(r"[+-]?(?:[0-9]{1,15}(?:\.[0-9]{0,7})?|\.[0-9]{1,7})")


def evaluate(task, first="", second=""):
    """Use the same unit for both amounts. Negative profit is valid for margin."""
    if task == "decision":
        return "Human review required"
    if task not in TASKS:
        return "Unsupported task"
    if first is None or second is None:
        return "Missing input"
    if not isinstance(first, str) or not isinstance(second, str):
        return "Invalid input"
    first, second = first.strip(), second.strip()
    if task == "classify":
        description = " ".join(first.casefold().split())
        direction = second.casefold()
        return LABELS.get((description, direction), "Needs review")
    if not first or not second:
        return "Missing input"
    if not AMOUNT.fullmatch(first) or not AMOUNT.fullmatch(second):
        return "Invalid input"
    a, b = Decimal(first), Decimal(second)
    if b < 0 or (task != "profit_margin" and a < 0):
        return "Invalid input"
    if task in RATIOS and not b:
        return "Undefined"
    with localcontext() as ctx:
        ctx.prec = 50
        if task in ("current_ratio", "debt_to_equity"):
            return f"{a / b:.2f}x" if a else "0.00x"
        if task == "profit_margin":
            return f"{100 * a / b:.2f}%" if a else "0.00%"
        # Amounts are in lakh. Two decimals alone can hide a real profit or loss.
        amount = (a - b).normalize()
        places = max(2, -amount.as_tuple().exponent)
        return f"{amount:.{places}f}" if amount else "0.00"


def run(case=None, *, source_path=ROOT / "synthetic_data.csv"):
    seen = set()
    with source_path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        if next(reader, None) != FIELDS:
            raise ValueError(f"Expected columns {', '.join(FIELDS)} in synthetic_data.csv")
        for row in reader:
            where = f"synthetic_data.csv line {reader.line_num}"
            if len(row) != len(FIELDS):
                raise ValueError(f"{where} needs six fields. Leave missing amounts blank.")
            code, task, first, second, unit, expected = row
            if not re.fullmatch(r"F[0-9]{2,}", code) or code in seen:
                raise ValueError(f"{where} needs a unique ID such as F01.")
            seen.add(code)
            if case is not None and case != code:
                continue
            if task not in TASKS or not expected.strip():
                raise ValueError(f"{where} needs a supported task and an expected result.")
            required = "category" if task == "classify" else "INR lakh"
            if unit != required:
                raise ValueError(f"{where} needs the unit '{required}'.")
            actual = evaluate(task, first, second)
            yield [code, expected, actual, "PASS" if actual == expected else "FAIL"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--case", help="Show a single example, such as F04.")
    group.add_argument("--write", action="store_true", help="Save the full test report.")
    args = parser.parse_args()
    try:
        results = list(run(args.case))
    except (OSError, ValueError, csv.Error) as err:
        parser.error(str(err))
    if not results:
        parser.error("No matching examples.")
    for code, expected, actual, status in results:
        print(f"{code}  {status:<4}  {actual} (expected {expected})")
    if any(r[-1] != "PASS" for r in results):
        raise SystemExit(1)
    if args.write:
        with (ROOT / "test_results.csv").open("w", encoding="utf-8", newline="") as target:
            writer = csv.writer(target, lineterminator="\n")
            writer.writerow(REPORT)
            writer.writerows(results)
