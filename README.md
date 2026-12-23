# BookNest Library System

Python + OOP, Data Structures & Algorithms, and SQL (SQLite). All data is synthetic.

## Setup

Windows (PowerShell):

    python -m venv booknest-env
    .\booknest-env\Scripts\Activate.ps1
    pip install -r requirements.txt

macOS / Linux / Git Bash:

    python3 -m venv booknest-env
    source booknest-env/bin/activate        # Git Bash on Windows: source booknest-env/Scripts/activate
    pip install -r requirements.txt

`requirements.txt` has no packages (standard library only), so the install step changes nothing.

## Run

| File | Command | Status |
|---|---|---|
| schema.sql / queries.sql | run through Python's `sqlite3` module (see below) | TBD |
| booknest.py | `python booknest.py` | TBD |
| dsa_tools.py | `python dsa_tools.py` | TBD |
| db_layer.py | `python db_layer.py` | TBD |

SQL files are run with Python's built-in `sqlite3` module; a command is added once the files exist.
