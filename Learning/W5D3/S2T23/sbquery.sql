-- Scalar Subquery – Books Borrowed More Than Average

SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS borrow_count
FROM books b
JOIN loans l ON b.book_id = l.book_id
GROUP BY b.book_id, b.title
HAVING COUNT(l.loan_id) > (
    SELECT AVG(book_borrow_count)
    FROM (
        SELECT COUNT(loan_id) AS book_borrow_count
        FROM loans
        GROUP BY book_id
    ) AS borrowing_counts
);

-- EXISTS – Members with Active Loans

SELECT
    m.member_id,
    m.name,
    m.email
FROM members m
WHERE EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
      AND l.return_date IS NULL
);

-- Correlated Subquery – Each Member's Latest Loan

SELECT
    m.member_id,
    m.name,
    l.loan_id,
    l.book_id,
    l.loan_date,
    l.return_date
FROM members m
JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_date = (
    SELECT MAX(l2.loan_date)
    FROM loans l2
    WHERE l2.member_id = m.member_id
);

-- . WITH (CTE) – Books Borrowed More Than Average

WITH book_counts AS (
    SELECT
        b.book_id,
        b.title,
        COUNT(l.loan_id) AS borrow_count
    FROM books b
    JOIN loans l ON b.book_id = l.book_id
    GROUP BY b.book_id, b.title
),
average_count AS (
    SELECT AVG(borrow_count) AS avg_borrow_count
    FROM book_counts
)
SELECT
    bc.book_id,
    bc.title,
    bc.borrow_count
FROM book_counts bc
CROSS JOIN average_count ac
WHERE bc.borrow_count > ac.avg_borrow_count;

--  WITH (CTE) – Members with Active Loans

WITH active_loans AS (
    SELECT
        member_id,
        COUNT(*) AS active_loan_count
    FROM loans
    WHERE return_date IS NULL
    GROUP BY member_id
)
SELECT
    m.member_id,
    m.name,
    al.active_loan_count
FROM members m
JOIN active_loans al
    ON m.member_id = al.member_id;