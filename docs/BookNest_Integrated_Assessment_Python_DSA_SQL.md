# Integrated Assessment: BookNest Library System

`Python + OOP | Data Structures & Algorithms | Database (SQL)`

| topic | description |
| --- | --- |
| Coverage | **Python + OOP**: setup & syntax, functions, lists & strings, classes & objects, inheritance & polymorphism, encapsulation & abstraction, collections, exceptions, Pythonic essentials <br>**DSA**: Big-O, arrays & strings, searching & sorting, two pointers, hashing, stacks, queues, linked lists, recursion <br> **Database (SQL)**: SQL fundamentals, joins & aggregations, subqueries, design & normalisation, DML, transactions, indexes, connecting Python to a database |
| Total marks | 100 |
| Tools | Python 3 with a virtual environment, VS Code, Git, SQLite (DB Browser for SQLite or the sqlite3 module) |
| Submission |  GitHub repository link (or zip) named **booknest**, structured as shown in the Submission section


# Instructions 

- Answer all parts. Explanations must be in your own words.
- All names, emails and figures are **synthetic**. Do not use real people's data.
- Every program must run without errors from a fresh virtual environment. Paste your actual output into **answers.md** under each question.
- Write Big-O for every DSA function you write.
- Commit your work in small steps with clear messages; one big commit at the end loses marks in the viva.
## Scenario 
**BookNest** is a small library that lends books to students and staff. Books belong to genres, members borrow books for 14 days, and late returns are fined: **Rs.5 per day for students** and **Rs.2 per day for staff**. Students may hold **3** books at a time and staff **5**. Take **15 December 2026** as today's date wherever a question needs it. 

You will design and query BookNest's database, model the library in Python using OOP, write the search and data-handling utilities using core DSA, and finally connect Python to the database.

## Submission Structure 
    booknest/ 
        README.md # how to create the venv, install, and run each file 
        requirements.txt 
        schema.sql # Part A-DDL + data 
        queries.sql # Part A-all queries, labelled with question numbers 
        booknest.py # Part B-OOP model 
        dsa_tools.py # Part C-DSA functions with a small test block 
        db_layer.py # Part D-Python to database answers.md # written answers, ER diagram, outputs, Big-O table 

# Part A: Database (SQL) - 25 marks

BookNest's old record sheet looked like this:

Member | Email | Type | Books borrowed (title, author, genre, price, loan date, due date) |
| --- | --- |  --- | --- |
Anitha R | anitha@example.com | Student | Python Crash Path, R. Menon, Programming, 550, 2026-11-01, 2026-11-15; The Silent River, K. Das, Fiction, 350, 2026-11-20, 2026-12-04 |
Bharath K |  bharath@example.com | Staff | Data Stories, A. Iyer, Data, 420, 2026-10-10, 2026-10-24 |

**Q** | **Question** | **Marks** |
--- | --- | ---
| A1 | Normalise the sheet to **1NF, 2NF and 3NF**, naming the problem removed at each step. Then give one situation where BookNest might choose to **denormalise**, and the risk that comes with it. | 3 |
A2 | Draw the **ER diagram** for books, members and loans with primary keys, foreign keys and cardinality. Explain why loans is the right place for loan_date, due_date and fine. | 2 |
| A3  | Write the **DDL** in schema.sql with sensible data types, PRIMARY KEY, FOREIGN KEY, NOT NULL, UNIQUE (isbn, email) and CHECK constraints (price > 0; member type Student or Staff; available between 0 and copies). Load the Appendix data with INSERT statements.  | 3 |
A4 | **Filtering**: (a) Fiction books priced BETWEEN 300 and 400, most expensive first. (b) Books whose title contains *Python* (LIKE). (c) Members from Chennai or Madurai (IN) who joined during 2025. (d) The 3 most expensive books (LIMIT). | 4
A5 | **Joins**: (a) INNER JOIN: every book currently on loan (not returned) with member name, title and due date, earliest due date first.(b) LEFT JOIN: books that have never been borrowed.(c) RIGHT JOIN: every member with their number of loans, including members with none.(d) Explain what a FULL OUTER JOIN of books and loans would return here. | 3 |
A6 | **Aggregations**: (a) Members with 3 or more loans in total (GROUP BY, HAVING). (b) Per genre: number of loans, total fines and highest fine. (c) Per genre: average (1 decimal), minimum and maximum book price. | 3 |
A7 | **Subqueries**: (a) Books priced above the average book price.(b) Names of members who have an **overdue** loan (not returned and due before 15 Dec 2026). | 2 |
A8 | **DML & transactions**: Anitha returns loan L02 on 2026-12-15. In one transaction, update the 3 loan's return_date and fine (work out the fine) and increase the book's available count, then COMMIT. Show a second transaction that is ROLLED BACK and prove nothing changed. Explain **ACID** using this example. | 3 |
A9 | **Indexes**: run EXPLAIN QUERY PLAN for *SELECT * FROM loans WHERE member_id = 'M101'*, create an index that helps, and run it again. Paste both plans. Name one case where adding an index is **not** a good idea. |  2

# Part B: Python + OOP 30 marks

###### Build **booknest.py** to this specification:

| Item |  Specification |  
| --- | --- | 
| Exceptions |  LibraryError (base), and BookUnavailableError, BorrowLimitError, MemberNotFoundError that inherit from it. | 
| Decorator |  log_action : prints [LOG] <function name> called before running the function. Apply it to Library.borrow and Library.give_back. |  |
| Book |  Class attribute total_books counting every Book created. Attributes isbn, title, author, genre, price; _copies (protected) with default 1; available as a @property whose setter raises ValueError if the value is below 0 or above _copies. Method describe(). |  
| Member (abstract, ABC) |  member_id, name, email; a private list of borrowed books exposed only as a copy through a loans property. Abstract borrow_limit (property) and fine_per_day(). borrow(book) raises BorrowLimitError or BookUnavailableError; return_book(book, days_late=0) returns the fine. describe(). |  
| StudentMember, StaffMember |  Limits 3 and 5; fines 5 and 2 per day. StaffMember overrides describe() using super(). | 
| Library |  Dicts of books (by isbn) and members (by id); running total of fines. add_books(*books); add_member(member, **details) that sets extra attributes such as city; borrow(member_id, isbn) and give_back(member_id, isbn, days_late=0) that raise MemberNotFoundError for an unknown id; genre_titles() using a dict comprehension; books_on_loan() as a generator yielding (member name, title). | 
| print_report(items) | A plain function that calls describe() on any objects passed in (duck typing): it must work for both books and members.

In _main()_ : add the five books and two members below; try to set available = 2 on a book with 0 copies and handle the error; process the actions list in a loop with **try / except / finally** so a failure never stops the program; print both reports, books on loan, titles by genre, books under Rs.400 using **filter + lambda**, prices with 10% GST using **map + lambda**, total fines and total Book objects created.
```py
# Books (isbn, title, author, genre, price, copies) 
# ISBN-1001 Python Crash Path, R. Menon, Programming, 550, 2 
# ISBN-1002 Data Stories, A. Iyer, Data, 420, 1 
# ISBN-1003 The Silent River, K. Das, Fiction, 350, 3 
# ISBN-1004 Learning SQL Fast, R. Menon, Programming, 480, 2 
# ISBN-1005 Monsoon Letters, S. Rao, Fiction, 299, 1 
# Members: StudentMember M101 Anitha R (city Chennai), StaffMember M102 Bharath K (city Madurai) 
actions = [("borrow", "M101", "ISBN-1001"), ("borrow", "M101", "ISBN-1005"), ("borrow", "M102", "ISBN-1005"), ("borrow", "M101", "ISBN-1003"), ("borrow", "M101", "ISBN-1004"), ("borrow", "M999", "ISBN-1002"), ("return", "M101", "ISBN-1005", 4), ("borrow", "M102", "ISBN-1005"), ("return", "M102", "ISBN-1005", 3),] 
```
| Q | Question |  Marks |
--- | --- | ---
| B1 | **Setup & basics** : README with exact commands to create and activate a venv and install from requirements.txt; clean indentation, f-strings, meaningful names.  | 3 |
| B2 | **Classes, objects, \_\_init__** : correct use of self, instance vs class attribute (total_books), public / _protected / __private conventions. |   6 |
| B3 | **Inheritance & polymorphism** : abstract Member, two subclasses, overriding, super(), duck typing in print_report().  | 6 |
| B4 | **Encapsulation & abstraction** : @property with validated setter, private loans list exposed safely, ABC with abstract members. |  5 |
| B5 | **Collections, comprehensions & exceptions** : dicts, lists, sets, tuple unpacking of actions, comprehension in genre_titles(), custom exception hierarchy, try / except / finally. | 5 |
| B6 | **Pythonic essentials** : *args, **kwargs, lambda with map and filter, the decorator, the generator. | 3 |
| B7 | In answers.md: explain two SOLID principles with an example from your own code, and say in two lines why Python has no true private attributes.  | 2 |
> **Self-check:** 3 actions should fail, total fines should be Rs.26, and 6 Book objects should be created in total.


# Part C: Data Structures & Algorithms - 25 marks
Write dsa_tools.py. Use this list as test data (the same 10 books as the database), with each book as a dictionary of isbn, title, author, genre and price. Add a test block under `if __name__ == "__main__":` that prints the result of every function. 

| Q | Question | Marks |
--- | --- | ---
| C1 | **Searching** : write linear_search(items, target) and binary_search(sorted_items, target).binary_search must also return the number of steps taken. Test both on the ISBN list for ISBN-1008 and ISBN-2000. Why does binary search need a sorted list? | 3 |
| C2 | **Sorting** : (a) trace **insertion sort** by hand on [7, 3, 9, 1, 5], showing the list after every pass, then write the function and confirm it matches. (b) In one or two lines each, explain how bubble sort and selection sort differ from insertion sort. (c) Use sorted() with a **key** to order books by genre A to Z, then price highest first. | 3 |
| C3 | **Strings + two pointers** : is_palindrome_title(title) that ignores case, spaces and punctuation, using two pointers (no reversing the string). Test with _Never Odd or Even, Monsoon Letters and Step on no pets!_ | 2 |
| C4 | **Hashing** : (a) genre_frequency(books) using a dict; (b) find_duplicates(isbns) using a set; (c) two_sum_budget(books, budget) that returns any two titles whose prices add up exactly to the budget in **one pass**, or None; test with 900, 1000 and 100; (d) group_by_author(books). | 5 |
| C5 | **Stack and queue** : class UndoStack (push, pop, peek, is_empty) on a Python list for the librarian's undo feature, and class Waitlist on **collections.deque** for book reservations (join, next_member, length). Both must raise a clear error when empty. Explain why a list is a poor choice for the queue. | 4 |
| C6 | **Linked list** : Node and LoanHistory (append, to_list by traversal, count) storing a member's loans in order. Explain the cost of append without a tail pointer. | 3 |
| C7 | **Recursion** : (a) sum_of_digits(n); (b) count_books(shelf) for a nested dict of sections; (c) fib(n). For each, mark the base case and recursive case. Explain why naive fib(35) is slow and one way to fix it. | 3 |
| C8  | Big-O : a table with time and space complexity for every function in C1 to C7, with a one-line reason each. | 2 |
```json
shelf = {"Fiction": {"Novels": 12, "Short stories": 5}, "Tech": {"Python": 8, "Data": {"SQL": 4, "Cloud": 3}}, "Magazines": 6}
```
>**Self-check:** binary search finds ISBN-1008 at index 7 in 2 steps; count_books(shelf) is 38; sum_of_digits(2026) is 10.

# Part D: Connecting Python to the Database 10 marks

Write **db_layer.py** using the **sqlite3** module (Python DB-API, PEP 249) against your schema.sql.

| Q | Question |  Marks |
| --- | --- | --- | 
| D1 | get_connection() and setup() that create the database from schema.sql. Turn on foreign keys. Explain what the connection and cursor objects each do. |   2 |
| D2 | member_loans(conn, member_id) using a **parameterized query** that joins loans and books. Print the result for M101. |  2 |
| D3 | Show the danger of string-formatted SQL: write unsafe_lookup(email) with an f-string and safe_lookup(email) with a placeholder. Call both with x' OR '1'='1 and explain the difference in rows returned. |  2 |
| D4 | return_book(conn, loan_id, return_date): look up the loan, calculate days late and the fine for that member type, update the loan and the book in **one transaction**, commit on success and **roll back** on any error. Return L02 and L05 on 2026-12-15, then try L02 again and L99, and show both are rejected and rolled back. | 3 |
| D5  | In 3 to 4 lines: what would change if you used SQLAlchemy ORM instead of raw sqlite3, and when would you choose each? |  1 |
> **Self-check:** returning L02 on 2026-12-15 gives a fine of Rs.55; returning L05 gives Rs.12.

# Part E: Viva - 10 marks 
- 15 minutes with the trainer: run all three Python files from a fresh venv and run three of your SQL queries.
- Explain one class, one DSA function and one transaction line by line. Answer questions on any topic in this paper.
- Marks: live demo 4, explanation 3, answers 3. 

# Marking Summary
| Part  | Area | Marks |  
--- | --- | ---
| A |  Database (SQL) | 25 |  
| B |  Python + OOP | 30 |  
| C |  Data Structures & Algorithms | 25 |  
| D |  Connecting Python to the database | 10 |  
| E |  Viva | 10 
| |  **Total** | **100**

# Appendix: Data for Part A 
`books `
| book_i d | isbn | title | author | genre | price | copies |  | available |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B01 | ISBN-1001 | Python Crash Path |   R. Menon | Programming | 550 | 2 |  | 1 |
| B02 | ISBN-1002 | Data Stories |  A. Iyer | Data | 420 | 1 |  | 1 |
| B03 | ISBN-1003 | The Silent River |  K. Das | Fiction | 350 | 3 |  | 1 |
| B04 | ISBN-1004 | Learning SQL Fast |  R. Menon | Programming | 480 | 2 |  | 1 |
| B05 | ISBN-1005 | Monsoon Letters   | S. Rao | Fiction | 299 | 1 |  | 0 |
| B06 | ISBN-1006 | Algorithms Made Easy   | P. Nair | Programming | 650 | 1 |  | 0 |
| B07 | ISBN-1007 | Never Odd or Even  | T. Bose | Fiction | 380 | 1 |  | 1 |
| B08 | ISBN-1008 | Cloud Basics |   A. Iyer | Data | 520 | 2 |  | 2 |
| B09 | ISBN-1009 | Python for Data |   M. Khan | Data | 600 | 1 |  | 0 |
| B10 | ISBN-1010 | Hill Station Tales |  K. Das | Fiction | 310 | 2 |  | 2 |
` members` 
| member_id | name | email |  member_type | city |  join_date | 
| M101 | Anitha R |  anitha@example.com |  Student | Chennai |  2025-06-10 |
| M102 | Bharath K | bharath@example.com | Staff | Madurai |  2024-11-02   |
| M103 | Celina D |  celina@example.com   | Student | Chennai |  2025-01-15 |  |
| M104 | Dinesh M |  dinesh@example.com   | Student | Coimbatore |  2026-02-20 |  |
| M105 | Eswari P |  eswari@example.com   | Staff | Trichy |  2025-08-30 |  |
| M106 | Faizal A |  faizal@example.com   | Student | Madurai |  2026-07-01 |  |
`loans `
| loan_id | book_id | member_id | loan_date | due_date | return_date | fine |
| L01 | B01 | M101 |  2026-11-01 |  2026-11-15 | 2026-11-14 |  0 |
| L02 | B03 | M101 |   2026-11-20 |  2026-12-04 | NULL | 0 | 
| L03 | B06 | M101 |   2026-12-01 |  2026-12-15 | NULL | 0  | 
| L04 | B02 | M102 |   2026-10-10 |  2026-10-24 | 2026-10-30  | 12 |
| L05 | B04 | M102 |   2026-11-25 |  2026-12-09 | NULL |  0 | 
| L06 | B09 | M103 |   2026-11-05 |  2026-11-19 | 2026-11-25  | 30 |
| L07 | B05 | M103 |   2026-12-02 |  2026-12-16 | NULL |  0 | 
| L08 | B07 | M104 |   2026-11-10 |  2026-11-24 | 2026-11-24  | 0 |
| L09 | B08 | M105 |   2026-11-12 |  2026-11-26 | 2026-11-28   | 4 |
| L10 | B01 | M105 |   2026-12-05 |  2026-12-19 | NULL |  0  | 
| L11 | B03 | M104 |   2026-12-03 |  2026-12-17 | NULL |  0  | 
| L12 | B09 | M101 |   2026-12-08 |  2026-12-22 | NULL |  0  | 