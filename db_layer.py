"""BookNest database layer (Part D) using the sqlite3 module (Python DB-API, PEP 249)."""
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_PATH = HERE / "booknest.db"
SCHEMA_PATH = HERE / "schema.sql"


# ---------- D1 Connection and setup ----------
def get_connection(path=DB_PATH):
    """Open the database with foreign-key enforcement turned on."""
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")  # SQLite leaves this off by default
    return conn


def setup(path=DB_PATH):
    """(Re)create the database from schema.sql and return an open connection."""
    conn = get_connection(path)
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))  # drops + recreates tables
    conn.execute("PRAGMA foreign_keys = ON")  # make sure it is on after the script
    return conn


# ---------- D2 Parameterized query ----------
def member_loans(conn, member_id):
    """Loans of one member joined with book details. The ? placeholder keeps data
    separate from the SQL text."""
    cursor = conn.execute(
        """SELECT l.loan_id, b.title, l.loan_date, l.due_date, l.return_date, l.fine
           FROM loans l
           JOIN books b ON b.book_id = l.book_id
           WHERE l.member_id = ?
           ORDER BY l.loan_date""",
        (member_id,),
    )
    return cursor.fetchall()


# ---------- D3 SQL injection demo ----------
def unsafe_lookup(conn, email):
    """UNSAFE: the email is pasted into the SQL text with an f-string."""
    sql = f"SELECT member_id, name, email FROM members WHERE email = '{email}'"
    return conn.execute(sql).fetchall()


def safe_lookup(conn, email):
    """SAFE: the email is passed as a bound parameter."""
    return conn.execute(
        "SELECT member_id, name, email FROM members WHERE email = ?", (email,)
    ).fetchall()


if __name__ == "__main__":
    conn = setup()
    print("D1 Database created from schema.sql; foreign_keys =",
          conn.execute("PRAGMA foreign_keys").fetchone()[0])

    print("\nD2 member_loans(conn, 'M101'):")
    for row in member_loans(conn, "M101"):
        print(" ", row)

    print("\nD3 SQL injection demo")
    payload = "x' OR '1'='1"
    print("  unsafe SQL text would be:",
          f"SELECT ... WHERE email = '{payload}'")
    print("  unsafe_lookup(payload):", unsafe_lookup(conn, payload))
    print("  safe_lookup(payload):  ", safe_lookup(conn, payload))
    print("  safe_lookup('anitha@example.com'):", safe_lookup(conn, "anitha@example.com"))
    conn.close()
