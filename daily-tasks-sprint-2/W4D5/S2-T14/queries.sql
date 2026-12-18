
-- =====================================================
-- W4D5 - S2-T14
-- SQL DML, Queries and Transactions
-- Database: library_db
-- =====================================================

-- 1. Select database
USE library_db;


-- =====================================================
-- PART 1: INSERT SEED DATA
-- =====================================================

-- Insert seed data into books table
INSERT INTO books (title, author, isbn, published_year)
VALUES
('Harry Potter', 'J.K. Rowling', '9780747532699', 1997),
('The Alchemist', 'Paulo Coelho', '9780061122415', 1988),
('Wings of Fire', 'A.P.J. Abdul Kalam', '9788173711466', 1999);

-- Insert seed data into members table
INSERT INTO members (member_name, email, phone)
VALUES
('Karthik', 'karthik@example.com', '9876500001'),
('Divya', 'divya@example.com', '9876500002'),
('Rahul', 'rahul@example.com', '9876500003');

-- Insert seed data into loans table
INSERT INTO loans (book_id, member_id, loan_date, return_date)
VALUES
(3, 3, '2026-12-10', NULL),
(4, 4, '2026-12-11', '2026-12-15'),
(5, 5, '2026-12-12', NULL);


-- =====================================================
-- PART 2: 10 SELECT QUERIES
-- =====================================================

-- Query 1: Display all books
SELECT *
FROM books;


-- Query 2: Display all members
SELECT *
FROM members;


-- Query 3: Display books published after 1950
SELECT *
FROM books
WHERE published_year > 1950;


-- Query 4: Display books in alphabetical order
SELECT *
FROM books
ORDER BY title ASC;


-- Query 5: Display the first three books
SELECT *
FROM books
LIMIT 3;


-- Query 6: Display members whose names start with D
SELECT *
FROM members
WHERE member_name LIKE 'D%';


-- Query 7: Display loan details with book information
SELECT
    l.loan_id,
    b.title,
    l.loan_date,
    l.return_date
FROM loans AS l
INNER JOIN books AS b
ON l.book_id = b.book_id;


-- Query 8: Display loan details with member information
SELECT
    l.loan_id,
    m.member_name,
    l.loan_date,
    l.return_date
FROM loans AS l
INNER JOIN members AS m
ON l.member_id = m.member_id;


-- Query 9: Count the total loans for each book
SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS total_loans
FROM books AS b
LEFT JOIN loans AS l
ON b.book_id = l.book_id
GROUP BY b.book_id, b.title;


-- Query 10: Display currently borrowed books
SELECT
    b.title,
    m.member_name,
    l.loan_date
FROM loans AS l
INNER JOIN books AS b
ON l.book_id = b.book_id
INNER JOIN members AS m
ON l.member_id = m.member_id
WHERE l.return_date IS NULL;


-- =====================================================
-- PART 3: TRANSACTION AND ROLLBACK
-- =====================================================

-- Check the number of existing loan records
SELECT COUNT(*) AS before_count
FROM loans;


-- Start a transaction
START TRANSACTION;


-- Insert a valid loan record
INSERT INTO loans (book_id, member_id, loan_date, return_date)
VALUES (1, 1, '2026-12-18', NULL);


-- Force an error using an invalid book_id
-- This violates the foreign key constraint
INSERT INTO loans (book_id, member_id, loan_date, return_date)
VALUES (9999, 1, '2026-12-18', NULL);


-- Roll back all changes in the transaction
ROLLBACK;


-- =====================================================
-- PART 4: VERIFY ROLLBACK
-- =====================================================

-- Check loan count after rollback
SELECT COUNT(*) AS after_count
FROM loans;


-- Display all loan records after rollback
SELECT *
FROM loans;


-- Compare before and after record counts
-- Both counts should be equal if rollback succeeded.


-- =====================================================
-- END OF S2-T14
-- =====================================================
