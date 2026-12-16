
USE library_db;

-- =========================================
-- Exercise 1: INNER JOIN
-- List every loan with member and book details
-- =========================================

SELECT
    l.loan_id,
    m.member_id,
    m.name AS member_name,
    m.email,
    b.book_id,
    b.title AS book_title,
    b.author,
    l.loan_date,
    l.return_date
FROM loans l
INNER JOIN members m
    ON l.member_id = m.member_id
INNER JOIN books b
    ON l.book_id = b.book_id;


-- =========================================
-- Exercise 2: LEFT JOIN
-- Find members who have never borrowed a book
-- =========================================

SELECT
    m.member_id,
    m.name AS member_name,
    m.email
FROM members m
LEFT JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_id IS NULL;


-- =========================================
-- Exercise 3: SELF JOIN
-- Find books written by the same author
-- =========================================

SELECT
    b1.title AS first_book,
    b2.title AS second_book,
    b1.author AS author_name
FROM books b1
INNER JOIN books b2
    ON b1.author_id = b2.author_id
    AND b1.book_id < b2.book_id
WHERE b1.author_id IS NOT NULL;


-- =========================================
-- Exercise 4: FOUR-TABLE JOIN
-- Display loan, member, book and author details
-- =========================================

SELECT
    l.loan_id,
    m.name AS member_name,
    b.title AS book_title,
    a.name AS author_name,
    a.country,
    l.loan_date,
    l.return_date
FROM loans l
INNER JOIN members m
    ON l.member_id = m.member_id
INNER JOIN books b
    ON l.book_id = b.book_id
LEFT JOIN authors a
    ON b.author_id = a.id;