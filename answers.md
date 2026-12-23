# BookNest: Answers

All names, emails and figures are synthetic. "Today" is 15 December 2026. Every output below was produced by running the files in this repository (`python booknest.py`, `python dsa_tools.py`, `python db_layer.py`, and the SQL files through Python's `sqlite3` module, SQLite 3.50.4). SQL for each question is in `queries.sql`, labelled with the question number.

| Part | Marks | File(s) |
| --- | --- | --- |
| A Database (SQL) | 25 | schema.sql, queries.sql |
| B Python + OOP | 30 | booknest.py |
| C DSA | 25 | dsa_tools.py |
| D Python to database | 10 | db_layer.py |

---

# Part A: Database (SQL)

## A1. Normalisation

The old record sheet is `Member | Email | Type | Books borrowed (title, author, genre, price, loan date, due date)`. Anitha's row holds two books inside one cell.

**Unnormalised problem:** the "Books borrowed" cell holds a repeating group (several books, each with six facts), so a member cannot be queried or updated book by book.

**1NF: one value per cell, one row per loan.** Each book borrowed gets its own row, and the member details are repeated on each row:

`(member_email, member_name, member_type, title, author, genre, price, loan_date, due_date)` with key `(member_email, title, loan_date)`.

*Problem removed:* repeating groups / multi-valued cells.

**2NF: remove partial dependencies.** With a composite key, every other column must depend on the whole key. Member name and type depend only on `member_email`. Author, genre and price depend only on `title`. So the sheet is split into three tables:

- `members(member_id, name, email, member_type, city, join_date)`
- `books(book_id, isbn, title, author, genre, price, copies, available)`
- `loans(loan_id, book_id, member_id, loan_date, due_date, return_date, fine)`

*Problem removed:* partial dependency. Before the split, changing one book's price meant editing every loan row of that book (update anomaly), and a book that nobody had borrowed yet could not be stored at all (insert anomaly).

**3NF: remove transitive dependencies.** A non-key column must depend on the key and nothing else. Anything that depends on another non-key column is moved out. In BookNest the examples are the fine rate, which depends on `member_type` (Rs.5 student, Rs.2 staff), and any detail of a genre, which depends on `genre`. These are kept out of `loans` and `books` rows (the rate lives in the code that calculates the fine). In the tables above no non-key column depends on another non-key column, so they are in 3NF.

*Problem removed:* transitive dependency (a fact stored through another non-key column, so it is repeated and can disagree with itself).

**When to denormalise:** a front-desk screen that lists every overdue loan with the member name and book title is read many times a day. Joining three tables each time is slower, so BookNest could copy `member_name` and `book_title` into `loans`.

**Risk:** the copies can go out of date. If a member is renamed or a title is corrected, every copied row must be updated too. If one is missed, the same fact is stored two different ways, and the extra columns also cost more storage.

## A2. ER diagram

```mermaid
erDiagram
    MEMBERS ||--o{ LOANS : "borrows"
    BOOKS   ||--o{ LOANS : "is lent in"

    MEMBERS {
        TEXT member_id PK
        TEXT name
        TEXT email UK
        TEXT member_type "Student or Staff"
        TEXT city
        TEXT join_date
    }
    BOOKS {
        TEXT book_id PK
        TEXT isbn UK
        TEXT title
        TEXT author
        TEXT genre
        REAL price
        INTEGER copies
        INTEGER available
    }
    LOANS {
        TEXT loan_id PK
        TEXT book_id FK
        TEXT member_id FK
        TEXT loan_date
        TEXT due_date
        TEXT return_date "NULL until returned"
        INTEGER fine
    }
```

Plain-text version:

```
 members (PK member_id)            loans (PK loan_id)               books (PK book_id)
 +------------------+   1      N  +--------------------+  N      1  +------------------+
 | member_id        |-------------| member_id  (FK)    |------------| book_id          |
 | name, email ...  |  borrows    | book_id    (FK)    |  is lent in| isbn, title ...  |
 +------------------+             | loan_date          |            +------------------+
                                  | due_date           |
                                  | return_date, fine  |
                                  +--------------------+
```

**Cardinality:** one member can have many loans, and one book can appear in many loans. Each loan belongs to exactly one member and one book. So members and books are in a many-to-many relationship, and `loans` is the table that resolves it.

**Why `loan_date`, `due_date` and `fine` belong in `loans`:** they describe one particular event, one member borrowing one book on one day. They are not facts about the member alone (a member borrows many books on different days) or about the book alone (a book is lent many times). Only a row that holds both foreign keys can store them without repeating anything.

## A3. DDL and data

`schema.sql` creates `books`, `members` and `loans` with primary keys, foreign keys, NOT NULL, `UNIQUE (isbn)`, `UNIQUE (email)` and these CHECK constraints: `price > 0`; `member_type IN ('Student','Staff')`; `available BETWEEN 0 AND copies`. It then loads the Appendix data with INSERT statements. It starts with `DROP TABLE IF EXISTS`, so it can be re-run.

Check run (loading the file and then trying bad rows):

```
rows loaded: books 10, members 6, loans 12
price 0                  -> CHECK constraint failed: price > 0
member_type 'Other'      -> CHECK constraint failed: member_type IN ('Student', 'Staff')
available > copies       -> CHECK constraint failed: available BETWEEN 0 AND copies
duplicate email          -> UNIQUE constraint failed: members.email
duplicate isbn           -> UNIQUE constraint failed: books.isbn
unknown book_id in loan  -> FOREIGN KEY constraint failed
```

## A4. Filtering

**(a)** Fiction books priced between 300 and 400, most expensive first
```
title              | price
-------------------+------
Never Odd or Even  | 380.0
The Silent River   | 350.0
Hill Station Tales | 310.0
```

**(b)** Titles containing *Python*
```
title            
-----------------
Python Crash Path
Python for Data  
```

**(c)** Members from Chennai or Madurai who joined in 2025
```
name     | city    | join_date 
---------+---------+-----------
Anitha R | Chennai | 2025-06-10
Celina D | Chennai | 2025-01-15
```

**(d)** The 3 most expensive books
```
title                | price
---------------------+------
Algorithms Made Easy | 650.0
Python for Data      | 600.0
Python Crash Path    | 550.0
```

## A5. Joins

**(a)** INNER JOIN: books currently on loan, earliest due date first
```
name      | title                | due_date  
----------+----------------------+-----------
Anitha R  | The Silent River     | 2026-12-04
Bharath K | Learning SQL Fast    | 2026-12-09
Anitha R  | Algorithms Made Easy | 2026-12-15
Celina D  | Monsoon Letters      | 2026-12-16
Dinesh M  | The Silent River     | 2026-12-17
Eswari P  | Python Crash Path    | 2026-12-19
Anitha R  | Python for Data      | 2026-12-22
```

**(b)** LEFT JOIN: books never borrowed
```
book_id | title             
--------+-------------------
B10     | Hill Station Tales
```

**(c)** RIGHT JOIN: every member with their number of loans (Faizal has none)
```
member_id | name      | loan_count
----------+-----------+-----------
M101      | Anitha R  | 4         
M102      | Bharath K | 2         
M103      | Celina D  | 2         
M104      | Dinesh M  | 2         
M105      | Eswari P  | 2         
M106      | Faizal A  | 0         
```

**(d)** A FULL OUTER JOIN of `books` and `loans` returns every matching book and loan pair, plus the rows that have no match on the other side, filled with NULLs. Here that is the 12 loans, each paired with its book, plus one extra row for the book that was never borrowed (B10, *Hill Station Tales*) with NULL in all the loan columns. No loan is without a book (the foreign key forbids it), so no row has NULLs on the book side. The result is 13 rows.

## A6. Aggregations

**(a)** Members with 3 or more loans
```
name     | loan_count
---------+-----------
Anitha R | 4         
```

**(b)** Per genre: loans, total fines, highest fine
```
genre       | loans | total_fines | highest_fine
------------+-------+-------------+-------------
Data        | 4     | 46          | 30          
Fiction     | 4     | 0           | 0           
Programming | 4     | 0           | 0           
```

**(c)** Per genre: average price (1 decimal), minimum, maximum
```
genre       | avg_price | min_price | max_price
------------+-----------+-----------+----------
Data        | 513.3     | 420.0     | 600.0    
Fiction     | 334.8     | 299.0     | 380.0    
Programming | 560.0     | 480.0     | 650.0    
```

## A7. Subqueries

**(a)** Books priced above the average price
```
title                | price
---------------------+------
Algorithms Made Easy | 650.0
Python for Data      | 600.0
Python Crash Path    | 550.0
Cloud Basics         | 520.0
Learning SQL Fast    | 480.0
```

**(b)** Members with an overdue loan (not returned, due before 2026-12-15)
```
name     
---------
Anitha R 
Bharath K
```

## A8. DML and transactions

Anitha returns loan L02 on 2026-12-15. It was due on 2026-12-04, so it is 11 days late, and a student is fined Rs.5 per day: 11 x 5 = **Rs.55**.

The first transaction updates the loan's `return_date` and `fine`, raises the book's `available` count, and then commits. The second transaction makes the same kind of changes for loan L03 but ends in ROLLBACK. The outputs before, inside and after show that nothing changed.

```
-- A8 before
loan_id | return_date | fine
--------+-------------+-----
L02     | NULL        | 0   
book_id | available
--------+----------
B03     | 1        
-- A8 transaction 1: Anitha returns L02 (COMMIT)
BEGIN;
UPDATE loans SET return_date = '2026-12-15', fine = 55 WHERE loan_id = 'L02';
UPDATE books SET available = available + 1 WHERE book_id = 'B03';
COMMIT;
-- A8 after commit
loan_id | return_date | fine
--------+-------------+-----
L02     | 2026-12-15  | 55  
book_id | available
--------+----------
B03     | 2        
-- A8 transaction 2: ROLLED BACK (L03 returned on time; nothing must change)
loan_id | return_date | fine
--------+-------------+-----
L03     | NULL        | 0   
book_id | available
--------+----------
B06     | 0        
BEGIN;
UPDATE loans SET return_date = '2026-12-15', fine = 0 WHERE loan_id = 'L03';
UPDATE books SET available = available + 1 WHERE book_id = 'B06';
-- inside the open transaction the changes are visible:
loan_id | return_date
--------+------------
L03     | 2026-12-15 
ROLLBACK;
-- after ROLLBACK both rows are back to their original values (return_date NULL, available 0):
loan_id | return_date | fine
--------+-------------+-----
L03     | NULL        | 0   
book_id | available
--------+----------
B06     | 0        
-- A9 plan before the index
SCAN loans
CREATE INDEX idx_loans_member_id ON loans (member_id);
-- A9 plan after the index
SEARCH loans USING INDEX idx_loans_member_id (member_id=?)
```

**ACID with this example**

- **Atomicity:** returning a book is two updates (the loan row and the book's available count). They succeed together or not at all. The rolled-back transaction shows L03 and B06 are back to their original values.
- **Consistency:** the database moves from one valid state to another. The rules (`available` between 0 and `copies`, `fine >= 0`, valid foreign keys) hold before and after. If the return would push `available` above `copies`, the CHECK would fail and the whole transaction would be undone.
- **Isolation:** while the transaction is open, other connections do not see a half-finished state, such as a loan marked returned while the book count has not yet gone up. They see the data only after COMMIT.
- **Durability:** once COMMIT succeeds, the return (fine 55, `available` 2) is stored permanently and survives a crash or power cut.

## A9. Indexes

The two plans for `SELECT * FROM loans WHERE member_id = 'M101'` are printed at the end of the A8 transcript above:

- **Before the index:** `SCAN loans` (every row is read)
- **After `CREATE INDEX idx_loans_member_id ON loans (member_id)`:** `SEARCH loans USING INDEX idx_loans_member_id (member_id=?)` (jumps straight to M101's rows)

**When an index is not a good idea:** on a column with very few distinct values, such as `member_type` (only Student or Staff). Each value matches about half the table, so the database gains almost nothing, but every INSERT and UPDATE still has to maintain the index. The same applies to very small tables and to write-heavy tables.
