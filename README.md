# BookNest Library System

Python + OOP, Data Structures & Algorithms, and SQL (SQLite). All names, emails and figures are synthetic.

## Files

| File | Part | Purpose |
|---|---|---|
| `schema.sql` | A | Tables, constraints and Appendix data (re-runnable) |
| `queries.sql` | A | Labelled queries for A4-A9 (A8 changes data; run it on a fresh DB) |
| `booknest.py` | B | OOP library model and demo |
| `dsa_tools.py` | C | DSA functions and test output |
| `db_layer.py` | D | Python to SQLite layer (rebuilds `booknest.db`) |
| `answers.md` | all | Written answers, ER diagram, real outputs, Big-O table |
| `requirements.txt` | - | No third-party packages (standard library only) |

## Setup

Windows (PowerShell), from the project folder:

    python -m venv booknest-env
    .\booknest-env\Scripts\Activate.ps1
    pip install -r requirements.txt

macOS / Linux / Git Bash:

    python3 -m venv booknest-env
    source booknest-env/bin/activate        # Git Bash on Windows: source booknest-env/Scripts/activate
    pip install -r requirements.txt

`pip install` installs nothing, because the project has no third-party dependencies.

## Run

With the venv active, run each file from the project folder:

    python booknest.py      # Part B: prints the reports, 3 failed actions, fines Rs.26
    python dsa_tools.py     # Part C: prints every DSA function's result
    python db_layer.py      # Part D: rebuilds booknest.db, returns L02/L05, rejects L02/L99

`db_layer.py` creates `booknest.db` next to the code. The file is ignored by Git.

### Run the SQL files

No `sqlite3` command-line tool is needed. Python's built-in `sqlite3` module runs the files. This runs `schema.sql` and then every statement in `queries.sql` on a fresh in-memory database:

    python -c "import sqlite3; c=sqlite3.connect(':memory:', isolation_level=None); c.executescript(open('schema.sql', encoding='utf-8').read()); print(c.execute('select count(*) from loans').fetchone())"

To see the query results, run the statements in `answers.md` (they are reproduced there with their real output).

## Expected results

| Check | Expected |
|---|---|
| `booknest.py` | 3 failed actions, total fines Rs.26, 6 Book objects |
| `dsa_tools.py` | ISBN-1008 at index 7 in 2 steps; `count_books` = 38; `sum_of_digits(2026)` = 10 |
| `db_layer.py` | L02 fine Rs.55, L05 fine Rs.12; rejected returns leave the DB unchanged |
| `schema.sql` | 10 books, 6 members, 12 loans; bad rows rejected by constraints |

## Notes

- Python 3.13 was used for development; SQLite 3.50.4 from the standard library (RIGHT and FULL OUTER JOIN need SQLite 3.39 or later).
- "Today" is fixed at 15 December 2026 in the data and the fine calculations.
