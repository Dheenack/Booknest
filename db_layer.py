"""BookNest database layer (Part D) using the sqlite3 module (Python DB-API, PEP 249)."""
import sqlite3
from datetime import date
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


# ---------- D4 Transactional return ----------
FINE_PER_DAY = {"Student": 5, "Staff": 2}  # same rates as booknest.py


def return_book(conn, loan_id, return_date):
    """Return a loan: compute the fine and update loan + book in ONE transaction.
    Commits on success; rolls back and re-raises on any error. Returns the fine."""
    try:
        row = conn.execute(
            """SELECT l.book_id, l.due_date, l.return_date, m.member_type
               FROM loans l JOIN members m ON m.member_id = l.member_id
               WHERE l.loan_id = ?""",
            (loan_id,),
        ).fetchone()
        if row is None:
            raise ValueError(f"Loan {loan_id} does not exist")
        book_id, due_date, already_returned, member_type = row
        if already_returned is not None:
            raise ValueError(f"Loan {loan_id} was already returned on {already_returned}")

        days_late = max(0, (date.fromisoformat(return_date)
                            - date.fromisoformat(due_date)).days)
        fine = days_late * FINE_PER_DAY[member_type]

        # The first UPDATE opens the transaction; both must succeed together.
        conn.execute("UPDATE loans SET return_date = ?, fine = ? WHERE loan_id = ?",
                     (return_date, fine, loan_id))
        conn.execute("UPDATE books SET available = available + 1 WHERE book_id = ?",
                     (book_id,))
        conn.commit()
        return fine
    except Exception:
        conn.rollback()
        raise


def _state(conn):
    """Snapshot used by the demo to prove a rejected return changes nothing."""
    loans = conn.execute("SELECT loan_id, return_date, fine FROM loans ORDER BY loan_id").fetchall()
    books = conn.execute("SELECT book_id, available FROM books ORDER BY book_id").fetchall()
    return loans, books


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
    print("\nD4 return_book on 2026-12-15")
    for loan_id in ("L02", "L05"):
        print(f"  {loan_id}: fine Rs.{return_book(conn, loan_id, '2026-12-15')}")
    before = _state(conn)
    for loan_id in ("L02", "L99"):
        try:
            return_book(conn, loan_id, "2026-12-15")
        except ValueError as error:
            print(f"  {loan_id} rejected and rolled back: {error}")
    print("  database unchanged by the rejected returns:", _state(conn) == before)
    conn.close()
