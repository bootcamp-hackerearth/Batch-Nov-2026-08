-- QUERY 1: SCALAR SUBQUERY
SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS total_borrowed
FROM books b
INNER JOIN loans l
    ON b.book_id = l.book_id
GROUP BY b.book_id, b.title
HAVING COUNT(l.loan_id) > (
    SELECT AVG(book_count)
    FROM (
        SELECT COUNT(*) AS book_count
        FROM loans
        GROUP BY book_id
    ) AS loan_counts
);


-- QUERY 2: EXISTS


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

-- QUERY 3: CORRELATED SUBQUERY

SELECT
    m.member_id,
    m.name,
    l.loan_id,
    l.book_id,
    l.loan_date,
    l.status
FROM members m
INNER JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_date = (
    SELECT MAX(l2.loan_date)
    FROM loans l2
    WHERE l2.member_id = m.member_id
);



-- QUERY 4: CTE USING WITH


WITH member_loans AS (
    SELECT
        member_id,
        COUNT(*) AS total_loans
    FROM loans
    GROUP BY member_id
)
SELECT
    m.name,
    COALESCE(ml.total_loans, 0) AS total_loans
FROM members m
LEFT JOIN member_loans ml
    ON m.member_id = ml.member_id;


-- QUERY 5: CTE USING WITH


WITH loan_report AS (
    SELECT
        l.loan_id,
        l.member_id,
        l.book_id,
        l.loan_date,
        l.status
    FROM loans l
)
SELECT
    m.name AS member_name,
    b.title AS book_title,
    lr.loan_date,
    lr.status
FROM loan_report lr
INNER JOIN members m
    ON lr.member_id = m.member_id
INNER JOIN books b
    ON lr.book_id = b.book_id;