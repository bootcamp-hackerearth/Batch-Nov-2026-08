
USE library_db;

-- ==========================================
-- 1. Count total books
-- ==========================================
SELECT COUNT(*) AS total_books
FROM books;


-- ==========================================
-- 2. Count total members
-- ==========================================
SELECT COUNT(*) AS total_members
FROM members;


-- ==========================================
-- 3. Calculate loan statistics
-- ==========================================
SELECT
    COUNT(*) AS total_loans,
    SUM(CASE WHEN return_date IS NOT NULL THEN 1 ELSE 0 END) AS returned_loans,
    SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS active_loans
FROM loans;


-- ==========================================
-- 4. Calculate book price statistics
-- ==========================================
SELECT
    AVG(price) AS average_price,
    MAX(price) AS highest_price,
    MIN(price) AS lowest_price
FROM books;


-- ==========================================
-- 5. Count books grouped by author
-- ==========================================
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author;


-- ==========================================
-- 6. Find authors who have more than one book
-- ==========================================
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
HAVING COUNT(*) > 1;


-- ==========================================
-- 7. Count loans grouped by member
-- ==========================================
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
LEFT JOIN loans l
ON m.member_id = l.member_id
GROUP BY m.member_id, m.name;


-- ==========================================
-- 8. Find members with more than one loan
-- ==========================================
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
JOIN loans l
ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > 1;


-- ==========================================
-- 9. Classify loans using CASE
-- ==========================================
SELECT
    loan_id,
    member_id,
    book_id,
    loan_date,
    due_date,
    return_date,
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN due_date < CURDATE() THEN 'Overdue'
        ELSE 'On Time'
    END AS loan_category
FROM loans;


-- ==========================================
-- 10. Count loans by category
-- ==========================================
SELECT
    SUM(CASE
        WHEN return_date IS NOT NULL THEN 1
        ELSE 0
    END) AS returned,

    SUM(CASE
        WHEN return_date IS NULL AND due_date < CURDATE() THEN 1
        ELSE 0
    END) AS overdue,

    SUM(CASE
        WHEN return_date IS NULL AND due_date >= CURDATE() THEN 1
        ELSE 0
    END) AS on_time

FROM loans;
