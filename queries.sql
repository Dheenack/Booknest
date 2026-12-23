-- BookNest queries (Part A). Run after schema.sql. "Today" = 2026-12-15.

-- A4(a) Fiction books priced between 300 and 400, most expensive first
SELECT title, price FROM books
WHERE genre = 'Fiction' AND price BETWEEN 300 AND 400
ORDER BY price DESC;

-- A4(b) Titles containing 'Python'
SELECT title FROM books WHERE title LIKE '%Python%';

-- A4(c) Members from Chennai or Madurai who joined during 2025
SELECT name, city, join_date FROM members
WHERE city IN ('Chennai', 'Madurai')
  AND join_date BETWEEN '2025-01-01' AND '2025-12-31';

-- A4(d) The 3 most expensive books
SELECT title, price FROM books ORDER BY price DESC LIMIT 3;

-- A5(a) INNER JOIN: books currently on loan (not returned), earliest due date first
SELECT m.name, b.title, l.due_date
FROM loans l
INNER JOIN books b   ON b.book_id = l.book_id
INNER JOIN members m ON m.member_id = l.member_id
WHERE l.return_date IS NULL
ORDER BY l.due_date ASC;

-- A5(b) LEFT JOIN: books that have never been borrowed
SELECT b.book_id, b.title
FROM books b
LEFT JOIN loans l ON l.book_id = b.book_id
WHERE l.loan_id IS NULL;

-- A5(c) RIGHT JOIN: every member with their number of loans, including members with none
-- (RIGHT JOIN needs SQLite 3.39+; the project runs 3.50.4)
SELECT m.member_id, m.name, COUNT(l.loan_id) AS loan_count
FROM loans l
RIGHT JOIN members m ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
ORDER BY m.member_id;

-- A5(d) is a written answer: see answers.md

-- A6(a) Members with 3 or more loans in total
SELECT m.name, COUNT(*) AS loan_count
FROM loans l
JOIN members m ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(*) >= 3;

-- A6(b) Per genre: number of loans, total fines, highest fine
SELECT b.genre, COUNT(l.loan_id) AS loans, SUM(l.fine) AS total_fines, MAX(l.fine) AS highest_fine
FROM loans l
JOIN books b ON b.book_id = l.book_id
GROUP BY b.genre
ORDER BY b.genre;

-- A6(c) Per genre: average price (1 decimal), minimum and maximum price
SELECT genre, ROUND(AVG(price), 1) AS avg_price, MIN(price) AS min_price, MAX(price) AS max_price
FROM books
GROUP BY genre
ORDER BY genre;

-- A7(a) Books priced above the average book price
SELECT title, price FROM books
WHERE price > (SELECT AVG(price) FROM books)
ORDER BY price DESC;

-- A7(b) Members with an overdue loan (not returned and due before 2026-12-15)
SELECT name FROM members
WHERE member_id IN (
    SELECT member_id FROM loans
    WHERE return_date IS NULL AND due_date < '2026-12-15'
);

-- A8 DML & transactions. NOTE: these statements change data; run them last.
-- Fine for L02: due 2026-12-04, returned 2026-12-15 = 11 days late x Rs.5 (Student) = Rs.55.
-- A8 before
SELECT loan_id, return_date, fine FROM loans WHERE loan_id = 'L02';
SELECT book_id, available FROM books WHERE book_id = 'B03';

-- A8 transaction 1: Anitha returns L02 (COMMIT)
BEGIN;
UPDATE loans SET return_date = '2026-12-15', fine = 55 WHERE loan_id = 'L02';
UPDATE books SET available = available + 1 WHERE book_id = 'B03';
COMMIT;

-- A8 after commit
SELECT loan_id, return_date, fine FROM loans WHERE loan_id = 'L02';
SELECT book_id, available FROM books WHERE book_id = 'B03';

-- A8 transaction 2: ROLLED BACK (L03 returned on time; nothing must change)
SELECT loan_id, return_date, fine FROM loans WHERE loan_id = 'L03';
SELECT book_id, available FROM books WHERE book_id = 'B06';
BEGIN;
UPDATE loans SET return_date = '2026-12-15', fine = 0 WHERE loan_id = 'L03';
UPDATE books SET available = available + 1 WHERE book_id = 'B06';
-- inside the open transaction the changes are visible:
SELECT loan_id, return_date FROM loans WHERE loan_id = 'L03';
ROLLBACK;
-- after ROLLBACK both rows are back to their original values (return_date NULL, available 0):
SELECT loan_id, return_date, fine FROM loans WHERE loan_id = 'L03';
SELECT book_id, available FROM books WHERE book_id = 'B06';
-- A8 ACID explanation is a written answer: see answers.md

-- A9 Indexes
-- A9 plan before the index
EXPLAIN QUERY PLAN SELECT * FROM loans WHERE member_id = 'M101';

CREATE INDEX idx_loans_member_id ON loans (member_id);

-- A9 plan after the index
EXPLAIN QUERY PLAN SELECT * FROM loans WHERE member_id = 'M101';
-- A9 case where an index is not a good idea: see answers.md
