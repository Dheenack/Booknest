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

---

# Part B: Python + OOP

Output of `python booknest.py` (used as evidence for B2 to B6):

```
Caught ValueError: available must be between 0 and 0, got 2
[LOG] borrow called
OK: M101 borrowed ISBN-1001
   processed: borrow M101 ISBN-1001
[LOG] borrow called
OK: M101 borrowed ISBN-1005
   processed: borrow M101 ISBN-1005
[LOG] borrow called
FAILED (BookUnavailableError): 'Monsoon Letters' has no available copy
   processed: borrow M102 ISBN-1005
[LOG] borrow called
OK: M101 borrowed ISBN-1003
   processed: borrow M101 ISBN-1003
[LOG] borrow called
FAILED (BorrowLimitError): Anitha R already holds 3 books
   processed: borrow M101 ISBN-1004
[LOG] borrow called
FAILED (MemberNotFoundError): No member with id M999
   processed: borrow M999 ISBN-1002
[LOG] give_back called
OK: M101 returned ISBN-1005, fine Rs.20
   processed: return M101 ISBN-1005
[LOG] borrow called
OK: M102 borrowed ISBN-1005
   processed: borrow M102 ISBN-1005
[LOG] give_back called
OK: M102 returned ISBN-1005, fine Rs.6
   processed: return M102 ISBN-1005

Failed actions: 3

Book report:
 - Python Crash Path by R. Menon [Programming] Rs.550 - 1/2 available
 - Data Stories by A. Iyer [Data] Rs.420 - 1/1 available
 - The Silent River by K. Das [Fiction] Rs.350 - 2/3 available
 - Learning SQL Fast by R. Menon [Programming] Rs.480 - 2/2 available
 - Monsoon Letters by S. Rao [Fiction] Rs.299 - 1/1 available

Member report:
 - Anitha R (M101) - 2/3 books on loan
 - Bharath K (M102) - 0/5 books on loan [Staff]

Books on loan:
 - Anitha R: Python Crash Path
 - Anitha R: The Silent River

Titles by genre: {'Data': ['Data Stories'], 'Fiction': ['The Silent River', 'Monsoon Letters'], 'Programming': ['Python Crash Path', 'Learning SQL Fast']}
Books under Rs.400: ['The Silent River', 'Monsoon Letters']
Prices with 10% GST: [('Python Crash Path', 605.0), ('Data Stories', 462.0), ('The Silent River', 385.0), ('Learning SQL Fast', 528.0), ('Monsoon Letters', 328.9)]

Total fines: Rs.26
Total Book objects created: 6
```

Self-check from the paper: 3 actions failed, total fines are Rs.26 (Rs.20 + Rs.6), and 6 `Book` objects were created (the five catalogue books plus one zero-copy book used to test the `available` setter).

## B1. Setup and basics

Commands (also in `README.md`):

```
python -m venv booknest-env
.\booknest-env\Scripts\Activate.ps1        # Windows PowerShell
source booknest-env/bin/activate           # macOS / Linux
pip install -r requirements.txt            # no packages: the project uses only the standard library
python booknest.py
```

The code uses 4-space indentation, f-strings for all messages, and descriptive names (`borrow_limit`, `fine_per_day`, `books_on_loan`).

## B2. Classes, objects and `__init__`

- `Book.__init__` stores the data on `self`, so every book object has its own `isbn`, `title`, `price`, and so on. These are **instance attributes**.
- `Book.total_books` is a **class attribute**: one counter shared by the whole class. `__init__` does `Book.total_books += 1`, so it counted 6 objects in the output above. Writing `self.total_books += 1` instead would only create a separate copy on one object.
- Access levels are by convention. `isbn`, `title` are **public**. `_copies` is **protected** (single underscore: "for the class and subclasses, please do not touch from outside"). `__loans` in `Member` is **private** (double underscore, which Python renames to `_Member__loans`).

## B3. Inheritance and polymorphism

- `Member` is an abstract base class. `StudentMember` (limit 3, Rs.5 per day) and `StaffMember` (limit 5, Rs.2 per day) inherit the shared `borrow`, `return_book` and `describe`, and **override** only what differs (`borrow_limit`, `fine_per_day`).
- `StaffMember.describe()` calls `super().describe()` and adds " [Staff]", so it reuses the parent text instead of copying it. This is visible in the member report: Bharath's line ends with `[Staff]`, Anitha's does not.
- **Polymorphism:** `Member.borrow` calls `self.borrow_limit`, and the right subclass answers. The same line gives 3 for Anitha and 5 for Bharath.
- **Duck typing:** `print_report(items)` just calls `item.describe()`. It does not check types, so it printed both the book report and the member report with the same function.

## B4. Encapsulation and abstraction

- `Book.available` is a `@property`. Its setter raises `ValueError` if the value is below 0 or above `_copies`. The output shows `available must be between 0 and 0, got 2` for the zero-copy book, so a bad value can never get in.
- `Member.__loans` is private. The `loans` property returns `list(self.__loans)`, a **copy**, so code outside cannot add or remove books by editing it. Only `borrow` and `return_book` change the real list, and they enforce the rules.
- `Member` inherits from `ABC` and declares `borrow_limit` (an abstract property) and `fine_per_day()` as abstract. Trying to create `Member(...)` directly fails with `TypeError: Can't instantiate abstract class Member ...`, and a subclass that forgets either one cannot be created either.

## B5. Collections, comprehensions and exceptions

- **dicts:** `Library.books` (by ISBN) and `Library.members` (by id) give direct lookup.
- **set and dict comprehension:** `genre_titles()` builds `{genre: [titles]}` with a dict comprehension over `sorted({b.genre ...})` (a set removes repeated genres). Output: `Titles by genre: {...}`.
- **tuple unpacking:** the loop `for action, member_id, isbn, *rest in actions` splits each action tuple; `*rest` catches the optional `days_late`, so three-item and four-item tuples both work.
- **exception hierarchy:** `LibraryError` is the base, and `BookUnavailableError`, `BorrowLimitError` and `MemberNotFoundError` inherit from it. One `except LibraryError` catches all three. The output shows one of each: the unavailable *Monsoon Letters*, Anitha's fourth book, and the unknown member M999.
- **try / except / finally:** each action is wrapped in `try`, failures are counted in `except`, and `finally` prints "processed" for every action, so a failure never stops the loop.

## B6. Pythonic essentials

- `*args`: `Library.add_books(*books)` accepts any number of books.
- `**kwargs`: `Library.add_member(member, **details)` sets extra attributes with `setattr`, e.g. `city="Chennai"`.
- `filter` + `lambda`: `filter(lambda b: b.price < 400, ...)` gave *The Silent River* and *Monsoon Letters*.
- `map` + `lambda`: `map(lambda b: (b.title, round(b.price * 1.10, 2)), ...)` gave prices with 10% GST.
- **decorator:** `@log_action` wraps `Library.borrow` and `Library.give_back` and prints `[LOG] borrow called` / `[LOG] give_back called` before each call (visible in the output).
- **generator:** `books_on_loan()` uses `yield` to give one `(member name, title)` at a time without building a list first.

## B7. SOLID and private attributes

**Single Responsibility Principle:** each class has one job. `Book` holds book data and its availability rule, `Member` holds borrowing rules, `Library` is the registry that finds members and books and adds up fines, and `print_report` only prints. When the fine rule changes, only `fine_per_day` in the member subclasses changes. `Library` and `Book` are untouched.

**Open/Closed Principle:** the code is open for extension and closed for modification. To add a new kind of member (say a `VisitorMember` with limit 1 and fine Rs.10) I only write a new subclass of `Member` with the two abstract members. `Library.borrow`, `Library.give_back` and `print_report` already work with it and need no edits.

**Why Python has no true private attributes:** Python does not enforce access. `__loans` is only renamed to `_Member__loans`, and anyone can still read it by that name. The language relies on naming conventions and on programmers choosing to respect them.

---

# Part C: Data Structures and Algorithms

Output of `python dsa_tools.py` is shown under each question. Test data is the same 10 books as the database.

## C1. Searching

```
C1 Searching
  linear_search(ISBN-1008) = 7
  binary_search(ISBN-1008) = (7, 2)  (index, steps)
  linear_search(ISBN-2000) = -1
  binary_search(ISBN-2000) = (-1, 4)  (index, steps)
```

`linear_search` checks items one by one (O(n)). `binary_search` returns the index and the number of steps: ISBN-1008 is found at **index 7 in 2 steps**; ISBN-2000 is not found (-1) after 4 steps.

**Why binary search needs a sorted list:** it looks at the middle item and then throws away one half. That is only correct if everything on the left is smaller and everything on the right is larger. On an unsorted list the target could be in the half that was discarded.

## C2. Sorting

**(a) Hand trace of insertion sort on `[7, 3, 9, 1, 5]`.** The sorted part is at the front, and each pass inserts the next item into it:

| Pass | Item inserted | What happens | List after the pass |
| --- | --- | --- | --- |
| start | | | [7, 3, 9, 1, 5] |
| 1 | 3 | 7 shifts right, 3 goes in front | [3, 7, 9, 1, 5] |
| 2 | 9 | already bigger than 7, stays | [3, 7, 9, 1, 5] |
| 3 | 1 | 9, 7, 3 all shift right, 1 goes first | [1, 3, 7, 9, 5] |
| 4 | 5 | 9 and 7 shift right, 5 goes after 3 | [1, 3, 5, 7, 9] |

The function with `trace=True` printed the same four lists, and the result matches (see output below).

```
C2 Sorting
  insertion_sort trace for [7, 3, 9, 1, 5]:
  pass 1: [3, 7, 9, 1, 5]
  pass 2: [3, 7, 9, 1, 5]
  pass 3: [1, 3, 7, 9, 5]
  pass 4: [1, 3, 5, 7, 9]
  result: [1, 3, 5, 7, 9]
  books by genre A-Z, price high to low:
    Data          600  Python for Data
    Data          520  Cloud Basics
    Data          420  Data Stories
    Fiction       380  Never Odd or Even
    Fiction       350  The Silent River
    Fiction       310  Hill Station Tales
    Fiction       299  Monsoon Letters
    Programming   650  Algorithms Made Easy
    Programming   550  Python Crash Path
    Programming   480  Learning SQL Fast
```

**(b) Bubble and selection sort compared with insertion sort.**

- *Bubble sort* repeatedly compares neighbours and swaps them if they are in the wrong order, so the largest value "bubbles" to the end on each pass. It makes many swaps, while insertion sort shifts items and places each one once.
- *Selection sort* finds the smallest item in the unsorted part and swaps it to the front, so it makes few swaps. But it does the full comparison scan even if the list is already sorted, whereas insertion sort is fast (about n steps) on a nearly sorted list.

**(c)** `sorted(books, key=lambda b: (b["genre"], -b["price"]))` orders by genre A to Z, and the minus sign on the price makes the highest price come first inside each genre (see the table above).

## C3. Strings and two pointers

```
C3 Palindromes
  is_palindrome_title('Never Odd or Even') = True
  is_palindrome_title('Monsoon Letters') = False
  is_palindrome_title('Step on no pets!') = True
```

`is_palindrome_title` keeps a `left` pointer at the start and a `right` pointer at the end. It skips characters that are not letters or digits, compares the two characters ignoring case, and moves both pointers inwards. It never builds a reversed string.

## C4. Hashing

```
C4 Hashing
  genre_frequency: {'Programming': 3, 'Data': 3, 'Fiction': 4}
  find_duplicates: ['ISBN-1003', 'ISBN-1008']
  two_sum_budget(900) = ('Python Crash Path', 'The Silent River')
  two_sum_budget(1000) = ('The Silent River', 'Algorithms Made Easy')
  two_sum_budget(100) = None
  group_by_author: {'R. Menon': ['Python Crash Path', 'Learning SQL Fast'], 'A. Iyer': ['Data Stories', 'Cloud Basics'], 'K. Das': ['The Silent River', 'Hill Station Tales'], 'S. Rao': ['Monsoon Letters'], 'P. Nair': ['Algorithms Made Easy'], 'T. Bose': ['Never Odd or Even'], 'M. Khan': ['Python for Data']}
```

- `genre_frequency` counts genres in a dict.
- `find_duplicates` remembers seen values in a set and collects repeats. The test list has ISBN-1003 and ISBN-1008 added again.
- `two_sum_budget` makes one pass. For each book it checks whether `budget - price` was already seen in a dict (price to title), so no second loop is needed. 900 gives *Python Crash Path* + *The Silent River* (550 + 350), 1000 gives *The Silent River* + *Algorithms Made Easy* (350 + 650), and 100 gives `None`.
- `group_by_author` collects titles in a dict of lists.

## C5. Stack and queue

```
C5 Stack and queue
  peek: delete loan | pop: delete loan | is_empty: False
  empty stack error: UndoStack is empty: nothing to undo
  waitlist length: 3 | next: M103 | length now: 2
  empty waitlist error: Waitlist is empty: no one is waiting
```

`UndoStack` uses a list: push is `append`, pop removes the last item (last in, first out). `Waitlist` uses `collections.deque`: `join` appends on the right and `next_member` uses `popleft` (first in, first out). Both raise an `IndexError` with a clear message when empty.

**Why a list is a poor choice for the queue:** `list.pop(0)` has to shift every remaining element one place left, so each removal costs O(n) and gets slower as the waitlist grows. `deque.popleft()` is O(1).

## C6. Linked list

```
C6 Linked list
  to_list: ['L01', 'L02', 'L03', 'L12'] | count: 4
```

`Node` holds `data` and a `next` link. `LoanHistory` keeps only a `head`. `append` walks to the last node, `to_list` and `count` walk the whole chain.

**Cost of append without a tail pointer:** O(n). To add at the end it must start from the head and follow every `next` link to find the last node. With a `tail` pointer it would be O(1).

## C7. Recursion

```
C7 Recursion
  sum_of_digits(2026) = 10
  count_books(shelf) = 38
  fib(10) = 55 | fib_memo(35) = 9227465
```

| Function | Base case | Recursive case |
| --- | --- | --- |
| `sum_of_digits(n)` | `n < 10`: return `n` | `n % 10 + sum_of_digits(n // 10)` |
| `count_books(shelf)` | the value is a number: return it | add up `count_books(part)` for every part of the nested dict |
| `fib(n)` | `n < 2`: return `n` | `fib(n - 1) + fib(n - 2)` |

**Why naive `fib(35)` is slow:** each call makes two more calls, and the same values are computed again and again (`fib(33)` is calculated many times, and so on). The number of calls grows roughly as 2^n, which for n = 35 is about 30 million calls. **Fix:** memoisation. `fib_memo` stores each result in a dictionary the first time, so every value is computed once and the work drops to O(n). (An iterative loop also works.)

## C8. Big-O table

n = size of the input. d = number of digits. s = number of entries in the shelf. g = number of genres.

| Function | Time | Space | Reason |
| --- | --- | --- | --- |
| `linear_search` | O(n) | O(1) | may check every item, keeps no extra data |
| `binary_search` | O(log n) | O(1) | halves the range each step, uses a few variables |
| `insertion_sort` | O(n^2) | O(1) extra | each item may shift past all earlier items; sorts in place (the function copies the list first, which is O(n)) |
| `sort_books_by_genre_then_price` | O(n log n) | O(n) | `sorted()` is Timsort and builds a new list |
| `is_palindrome_title` | O(n) | O(1) | two pointers cross the string once |
| `genre_frequency` | O(n) | O(g) | one pass, one dict entry per genre |
| `find_duplicates` | O(n) | O(n) | one pass, set lookups are O(1), the set can hold all items |
| `two_sum_budget` | O(n) | O(n) | one pass with a dict of seen prices |
| `group_by_author` | O(n) | O(n) | one pass, the dict holds every title |
| `UndoStack` push / pop / peek / is_empty | O(1) | O(1) | work at the end of a list |
| `Waitlist` join / next_member / length | O(1) | O(1) | deque works at both ends in constant time |
| `LoanHistory.append` | O(n) | O(1) | walks from the head to the last node |
| `LoanHistory.to_list` | O(n) | O(n) | visits every node and builds a list |
| `LoanHistory.count` | O(n) | O(1) | visits every node, one counter |
| `sum_of_digits` | O(d) | O(d) | one call per digit, call stack depth d |
| `count_books` | O(s) | O(depth) | visits every entry once, stack depth is the nesting depth |
| `fib` (naive) | O(2^n) | O(n) | two calls per call, repeated work; stack depth n |
| `fib_memo` | O(n) | O(n) | each value computed once, cache of n values |

---

# Part D: Connecting Python to the Database

Output of `python db_layer.py` is shown under each question. The program rebuilds `booknest.db` from `schema.sql` each time it runs.

## D1. Connection and setup

```
D1 Database created from schema.sql; foreign_keys = 1
```

`get_connection()` opens the SQLite file and runs `PRAGMA foreign_keys = ON`, because SQLite does not enforce foreign keys unless that is switched on for each connection. `setup()` reads `schema.sql` and runs it, which drops and recreates the tables and loads the data.

- The **connection** is the link to the database. It owns the transaction (`commit()`, `rollback()`) and is closed with `close()`.
- The **cursor** is what runs a statement and reads the results back (`execute`, `fetchone`, `fetchall`). I used the shortcut `conn.execute(...)`, which makes a cursor behind the scenes.

## D2. Parameterized query

```
D2 member_loans(conn, 'M101'):
  ('L01', 'Python Crash Path', '2026-11-01', '2026-11-15', '2026-11-14', 0)
  ('L02', 'The Silent River', '2026-11-20', '2026-12-04', None, 0)
  ('L03', 'Algorithms Made Easy', '2026-12-01', '2026-12-15', None, 0)
  ('L12', 'Python for Data', '2026-12-08', '2026-12-22', None, 0)
```

`member_loans` joins `loans` and `books` and uses `WHERE l.member_id = ?` with the value passed separately as `(member_id,)`.

## D3. The danger of string-formatted SQL

```
D3 SQL injection demo
  unsafe SQL text would be: SELECT ... WHERE email = 'x' OR '1'='1'
  unsafe_lookup(payload): [('M101', 'Anitha R', 'anitha@example.com'), ('M102', 'Bharath K', 'bharath@example.com'), ('M103', 'Celina D', 'celina@example.com'), ('M104', 'Dinesh M', 'dinesh@example.com'), ('M105', 'Eswari P', 'eswari@example.com'), ('M106', 'Faizal A', 'faizal@example.com')]
  safe_lookup(payload):   []
  safe_lookup('anitha@example.com'): [('M101', 'Anitha R', 'anitha@example.com')]
```

`unsafe_lookup` builds the SQL with an f-string, so the text `x' OR '1'='1` becomes part of the query: `WHERE email = 'x' OR '1'='1'`. The condition `'1'='1'` is always true, so **all 6 members** came back, including their emails. `safe_lookup` passes the value as a parameter (`WHERE email = ?`). SQLite treats it purely as data and looks for an email literally equal to that odd string, so it returned **0 rows**. The difference is that with a placeholder, user input can never change the structure of the query.

## D4. Transactional return

```
D4 return_book on 2026-12-15
  L02: fine Rs.55
  L05: fine Rs.12
  L02 rejected and rolled back: Loan L02 was already returned on 2026-12-15
  L99 rejected and rolled back: Loan L99 does not exist
  database unchanged by the rejected returns: True
```

`return_book(conn, loan_id, return_date)` looks up the loan and the member's type, rejects a missing or already returned loan, works out the days late (never below 0) and the fine (Rs.5 student, Rs.2 staff), then updates the loan and the book's `available` in one transaction. It calls `commit()` on success and `rollback()` on any error, then re-raises.

- L02 (student, 11 days late) gives **Rs.55** and L05 (staff, 6 days late) gives **Rs.12**, matching the self-check.
- Returning L02 again is rejected (already returned), and L99 is rejected (does not exist). The comparison line shows the database was exactly the same after the two rejected calls.
- Those two rejections happen before any update, so the rollback had nothing to undo. I also checked a failure *after* the first update: with a book's `available` already at its maximum, the second UPDATE breaks the CHECK constraint, `return_book` rolls back, and the loan row was left with `return_date` NULL. That check was run by hand and is not part of the program output.

## D5. SQLAlchemy ORM vs raw sqlite3

With SQLAlchemy ORM, tables become Python classes (`Book`, `Member`, `Loan`) and I would work with objects and relationships (`member.loans`) instead of writing SQL strings and unpacking tuples. It also makes switching to another database easier, but it adds a dependency, a learning curve and some overhead. I would choose raw `sqlite3` for a small project, a learning exercise, or when I need full control over the exact SQL. I would choose the ORM for a larger application with many related tables and when the database might change.
