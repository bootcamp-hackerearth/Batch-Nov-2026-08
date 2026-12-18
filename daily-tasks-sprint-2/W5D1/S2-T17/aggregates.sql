
-- =========================================================
-- W5D1 - S2-T17
-- SQL Aggregates & Grouping
-- Database: library_db
-- File: aggregates.sql
-- =========================================================

USE library_db;


-- =========================================================
-- QUERY 1: Count total books
-- COUNT(*) counts all records in the books table.
-- =========================================================

SELECT
    COUNT(*) AS total_books
FROM books;


-- =========================================================
-- QUERY 2: Count total members
-- COUNT(*) counts all registered library members.
-- =========================================================

SELECT
    COUNT(*) AS total_members
FROM members;


-- =========================================================
-- QUERY 3: Compute loan statistics
-- COUNT, MIN and MAX calculate loan statistics.
-- =========================================================

SELECT
    COUNT(*) AS total_loans,
    MIN(loan_date) AS first_loan_date,
    MAX(loan_date) AS latest_loan_date
FROM loans;


-- =========================================================
-- QUERY 4: Group books by author
-- COUNT(*) calculates the number of books per author.
-- =========================================================

SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
ORDER BY total_books DESC;


-- =========================================================
-- QUERY 5: Group members by loan count
-- LEFT JOIN includes members who have no loans.
-- =========================================================

SELECT
    m.member_id,
    m.member_name,
    COUNT(l.loan_id) AS total_loans
FROM members AS m
LEFT JOIN loans AS l
    ON m.member_id = l.member_id
GROUP BY m.member_id, m.member_name
ORDER BY total_loans DESC;


-- =========================================================
-- QUERY 6: Find members with more than one loan
-- HAVING filters grouped results.
-- =========================================================

SELECT
    m.member_id,
    m.member_name,
    COUNT(l.loan_id) AS total_loans
FROM members AS m
INNER JOIN loans AS l
    ON m.member_id = l.member_id
GROUP BY m.member_id, m.member_name
HAVING COUNT(l.loan_id) > 1;


-- =========================================================
-- QUERY 7: Find authors having more than one book
-- HAVING filters authors based on book count.
-- =========================================================

SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
HAVING COUNT(*) > 1;


-- =========================================================
-- QUERY 8: Classify loans using CASE
-- Returned: Book has a return date.
-- Overdue: Not returned and loan date is older than
--          30 days.
-- On Time: Not returned and not overdue.
-- =========================================================

SELECT
    loan_id,
    book_id,
    member_id,
    loan_date,
    return_date,
    CASE
        WHEN return_date IS NOT NULL
            THEN 'Returned'
        WHEN loan_date < DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            THEN 'Overdue'
        ELSE 'On Time'
    END AS loan_status
FROM loans;


-- =========================================================
-- QUERY 9: Count loans by status
-- CASE classifies each loan and COUNT summarizes
-- the number of loans in each status.
-- =========================================================

SELECT
    CASE
        WHEN return_date IS NOT NULL
            THEN 'Returned'
        WHEN loan_date < DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            THEN 'Overdue'
        ELSE 'On Time'
    END AS loan_status,
    COUNT(*) AS total_loans
FROM loans
GROUP BY loan_status;


-- =========================================================
-- QUERY 10: Display authors with average publication year
-- AVG calculates the average publication year.
-- MIN and MAX show the publication year range.
-- =========================================================

SELECT
    author,
    COUNT(*) AS total_books,
    ROUND(AVG(published_year), 2) AS average_year,
    MIN(published_year) AS earliest_year,
    MAX(published_year) AS latest_year
FROM books
GROUP BY author
ORDER BY average_year DESC;


-- =========================================================
-- END OF W5D1 - S2-T17
-- =========================================================
