"""Run offline from any directory with python -B check.py."""
import csv
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
HEADERS = {'FinAssist-AI/synthetic_data.csv': 'id task first second unit expected',
 'FinAssist-AI/test_results.csv': 'id expected actual result',
 'comparison.csv': 'date tool model technique full_prompt response reference '
                   'check issue revision'}
PAGES = ['FinAssist-AI/README.md',
 'FinAssist-AI/prompt_log.md',
 'FinAssist-AI/system_prompt.md',
 'README.md',
 'tests/test_finance.py']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        data = list(csv.reader(stream, strict=True))
    require(data and data[0] == HEADERS[name].split(), f"Check columns in {name}")
    for i, row in enumerate(data[1:], 2):
        require(len(row) == len(data[0]), f"Check {name} row {i}")
    return data[1:]


def check_files():
    for name in PAGES:
        require((ROOT / name).read_text(encoding="utf-8").strip(), f"Empty page: {name}")
    for name in HEADERS:
        rows(name)
    links = 0
    for p in ROOT.rglob("*"):
        parts = {part.lower() for part in p.relative_to(ROOT).parts}
        if parts & {".git", "__pycache__", ".venv"}:
            continue
        require(not p.is_symlink(), "Check for unexpected symbolic links")
        require(not parts & {"private", "submissions"}, "Move private drafts outside this repository")
        if not p.is_file():
            continue
        require(not p.name.lower().startswith((".env", "a1_", "a2_")) and
                p.suffix.lower() not in {".pem", ".key", ".p12", ".xlsx", ".xlsm"},
                "Remove private files before publication")
        if p.suffix.lower() not in {".md", ".csv", ".py", ".txt", ".yml", ".json", ".yaml"}:
            continue
        content = p.read_text(encoding="utf-8")
        require(not re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|(?:github_pat_|ghp_|sk-)[\w-]{18,}", content),
                f"Check possible private information in {p.name}")
        if p.suffix != ".md":
            continue
        for target in re.findall(r"\]\(([^)]+)\)", content):
            url = urlsplit(target)
            if url.scheme or not url.path:
                continue
            dest = (p.parent / unquote(url.path)).resolve()
            if dest.is_dir():
                dest = dest / "README.md"
            require(dest.is_relative_to(ROOT) and dest.is_file(), f"Broken link in {p.name}")
            links += 1
    print(f"Validated {len(HEADERS)} CSV layouts and {links} local links.")


def check_day():
    import runpy
    import unittest
    cases = list(runpy.run_path(str(ROOT / "FinAssist-AI/app.py"))["run"]())
    require(cases == rows("FinAssist-AI/test_results.csv"), "Refresh the FinAssist report")
    require(all(case[-1] == "PASS" for case in cases), "A FinAssist test failed")
    require(unittest.TextTestRunner().run(unittest.defaultTestLoader.discover(str(ROOT / "tests"))).wasSuccessful(),
            "FinAssist regression failed")
    print(f"{len(cases)} synthetic cases verified.")

if __name__ == "__main__":
    check_files()
    check_day()
