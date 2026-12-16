-- S2-T17: SQL Aggregates & Grouping

-- Query 1: Count total books
SELECT COUNT(*) AS total_books
FROM books;

-- Query 2: Count total members
SELECT COUNT(*) AS total_members
FROM members;

-- Query 3: Count total loan records
SELECT COUNT(*) AS total_loans
FROM loans;

-- Query 4: Find the earliest and latest loan dates
SELECT
    MIN(loan_date) AS earliest_loan,
    MAX(loan_date) AS latest_loan
FROM loans;

-- Query 5: Calculate average loan duration
SELECT AVG(DATEDIFF(return_date, loan_date)) AS average_loan_days
FROM loans
WHERE return_date IS NOT NULL;

-- Query 6: Count books grouped by author
SELECT author, COUNT(*) AS total_books
FROM books
GROUP BY author;

-- Query 7: Find members who have borrowed more than one book
SELECT member_id, COUNT(*) AS total_loans
FROM loans
GROUP BY member_id
HAVING COUNT(*) > 1;

-- Query 8: Classify loans based on return status
SELECT
    loan_id,
    member_id,
    CASE
        WHEN return_date IS NULL THEN 'Not Returned'
        ELSE 'Returned'
    END AS loan_status
FROM loans;

-- Query 9: Classify loans as Returned, On Time or Overdue
-- Assumption: Books should be returned within 14 days.

SELECT
    loan_id,
    member_id,
    loan_date,
    return_date,
    CASE
        WHEN return_date IS NULL
             AND DATEDIFF(CURDATE(), loan_date) > 14
            THEN 'Overdue'

        WHEN return_date IS NULL
            THEN 'Not Returned'

        WHEN DATEDIFF(return_date, loan_date) <= 14
            THEN 'On Time'

        ELSE 'Overdue'
    END AS loan_status
FROM loans;

-- Query 10: Count loans by their status
SELECT loan_status, COUNT(*) AS total_loans
FROM (
    SELECT
        CASE
            WHEN return_date IS NULL
                 AND DATEDIFF(CURDATE(), loan_date) > 14
                THEN 'Overdue'
            WHEN return_date IS NULL
                THEN 'Not Returned'
            WHEN DATEDIFF(return_date, loan_date) <= 14
                THEN 'On Time'
            ELSE 'Overdue'
        END AS loan_status
    FROM loans
) AS loan_summary
GROUP BY loan_status;