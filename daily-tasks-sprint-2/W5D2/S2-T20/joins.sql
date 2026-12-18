USE library_db;

-- ============================================
-- TASK 1: INNER JOIN
-- List every loan with member and book details
-- ============================================

SELECT
    l.loan_id,
    m.member_id,
    m.member_name,
    b.book_id,
    b.title AS book_title,
    l.loan_date,
    l.return_date
FROM loans l
INNER JOIN members m
    ON l.member_id = m.member_id
INNER JOIN books b
    ON l.book_id = b.book_id
ORDER BY l.loan_date;


-- ============================================
-- TASK 2: LEFT JOIN
-- Find members who have not borrowed any books
-- ============================================

SELECT
    m.member_id,
    m.member_name,
    m.email
FROM members m
LEFT JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_id IS NULL;


-- ============================================
-- TASK 3: SELF JOIN
-- Find books written by the same author
-- ============================================

SELECT
    b1.author,
    b1.book_id AS first_book_id,
    b1.title AS first_book,
    b2.book_id AS second_book_id,
    b2.title AS second_book
FROM books b1
INNER JOIN books b2
    ON b1.author = b2.author
    AND b1.book_id < b2.book_id
ORDER BY b1.author, b1.title;


-- ============================================
-- TASK 4: FOUR-TABLE REPORT
-- Pending the fourth table's name and structure.
--
-- The current library_db schema has:
-- 1. books
-- 2. members
-- 3. loans
--
-- Add the fourth table and its JOIN condition
-- once its structure is confirmed.
-- ============================================