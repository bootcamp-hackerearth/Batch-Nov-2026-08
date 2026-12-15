USE library_db;

SHOW TABLES;

-- 1. Display all books
SELECT * FROM books;


-- 2. Display all members
SELECT * FROM members;


-- 3. Display all loans
SELECT * FROM loans;


-- 4. Find books with price greater than 500
SELECT *
FROM books
WHERE price > 500;


-- 5. Find all currently borrowed books
SELECT *
FROM loans
WHERE status = 'Borrowed';


-- 6. Display loan details with book titles and member names
SELECT
    loans.loan_id,
    books.title,
    members.name,
    loans.loan_date,
    loans.due_date,
    loans.status
FROM loans
JOIN books ON loans.book_id = books.book_id
JOIN members ON loans.member_id = members.member_id;


-- 7. Count the total number of books
SELECT COUNT(*) AS total_books
FROM books;


-- 8. Count loans grouped by status
SELECT
    status,
    COUNT(*) AS total_loans
FROM loans
GROUP BY status;


-- 9. Find books that have never been borrowed
SELECT
    books.book_id,
    books.title
FROM books
LEFT JOIN loans ON books.book_id = loans.book_id
WHERE loans.loan_id IS NULL;


-- 10. Find the number of loans made by each member
SELECT
    members.member_id,
    members.name,
    COUNT(loans.loan_id) AS total_loans
FROM members
LEFT JOIN loans ON members.member_id = loans.member_id
GROUP BY members.member_id, members.name;


INSERT INTO loans
(book_id, member_id, loan_date, due_date, return_date, status)
VALUES
(1, 2, '2026-12-11', '2026-12-25', NULL, 'Borrowed');

INSERT INTO loans
(book_id, member_id, loan_date, due_date, status)
VALUES
(999, 1, '2026-12-11', '2026-12-25', 'Borrowed');

--  error: insert or update on table "loans" violates foreign key constraint "loans_book_id_fkey"

ROLLBACK;

select * from loans;