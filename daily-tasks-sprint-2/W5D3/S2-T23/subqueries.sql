USE library_db;


-- =====================================================
-- ASSIGNMENT 1: SCALAR SUBQUERY
-- Find books borrowed more than the average number
-- of loans per book.
-- =====================================================

SELECT
    b.book_id,
    b.title,
    b.author,
    COUNT(l.loan_id) AS total_loans
FROM books b
LEFT JOIN loans l
    ON b.book_id = l.book_id
GROUP BY
    b.book_id,
    b.title,
    b.author
HAVING COUNT(l.loan_id) > (
    SELECT AVG(book_loan_count)
    FROM (
        SELECT
            COUNT(l2.loan_id) AS book_loan_count
        FROM books b2
        LEFT JOIN loans l2
            ON b2.book_id = l2.book_id
        GROUP BY b2.book_id
    ) AS average_loans
)
ORDER BY total_loans DESC;


-- =====================================================
-- ASSIGNMENT 2: EXISTS
-- Find members who have an active loan.
-- Active loan means return_date IS NULL.
-- =====================================================

SELECT
    m.member_id,
    m.member_name,
    m.email
FROM members m
WHERE EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
      AND l.return_date IS NULL
);


-- =====================================================
-- ASSIGNMENT 3: CORRELATED SUBQUERY
-- Find each member's latest loan.
-- Members without loans are also displayed.
-- =====================================================

SELECT
    m.member_id,
    m.member_name,
    l.loan_id,
    l.book_id,
    l.loan_date,
    l.return_date
FROM members m
LEFT JOIN loans l
    ON l.loan_id = (
        SELECT l2.loan_id
        FROM loans l2
        WHERE l2.member_id = m.member_id
        ORDER BY
            l2.loan_date DESC,
            l2.loan_id DESC
        LIMIT 1
    )
ORDER BY m.member_id;


-- =====================================================
-- ASSIGNMENT 4: COMMON TABLE EXPRESSIONS (WITH)
-- REPORT 1: Complete loan details using WITH.
-- =====================================================

WITH loan_details AS (
    SELECT
        l.loan_id,
        m.member_name,
        b.title AS book_title,
        l.loan_date,
        l.return_date
    FROM loans l
    INNER JOIN members m
        ON l.member_id = m.member_id
    INNER JOIN books b
        ON l.book_id = b.book_id
)
SELECT
    loan_id,
    member_name,
    book_title,
    loan_date,
    return_date
FROM loan_details
ORDER BY loan_date DESC;


-- =====================================================
-- REPORT 2: Member-wise loan summary using WITH.
-- Display every member and their loan count.
-- =====================================================

WITH member_loan_counts AS (
    SELECT
        m.member_id,
        m.member_name,
        COUNT(l.loan_id) AS total_loans
    FROM members m
    LEFT JOIN loans l
        ON m.member_id = l.member_id
    GROUP BY
        m.member_id,
        m.member_name
)
SELECT
    member_id,
    member_name,
    total_loans
FROM member_loan_counts
ORDER BY total_loans DESC, member_name;