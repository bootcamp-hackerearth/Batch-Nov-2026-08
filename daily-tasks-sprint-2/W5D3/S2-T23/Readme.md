# W5D3 – Subqueries & Correlated Subqueries
## S2-T23 – Guided Hands-on Task

**File name:** `subqueries.sql`  
**Database:** `library_db`  
**MySQL version:** 8.0+

```sql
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
```

## Assignment explanations

### Assignment 1 – Scalar Subquery

- Counts how many times each book has been borrowed.
- The inner query calculates the average number of loans per book.
- The outer query displays books whose loan count is greater than the average.
- `HAVING` filters grouped results.

### Assignment 2 – EXISTS

- Checks whether a member has at least one active loan.
- `EXISTS` returns TRUE when a matching record is found.
- `return_date IS NULL` identifies books that have not yet been returned.

### Assignment 3 – Correlated Subquery

- Finds the latest loan for every member.
- The inner query uses the current member's ID.
- `ORDER BY loan_date DESC` finds the newest loan.
- `LIMIT 1` returns only one latest loan.
- `LEFT JOIN` ensures members without loans are also displayed.

### Assignment 4 – WITH (CTE)

**Report 1: Complete loan details**
- Uses a CTE named `loan_details`.
- Combines loans, members and books.
- Displays borrowing information in one report.

**Report 2: Member-wise loan summary**
- Uses a CTE named `member_loan_counts`.
- Calculates the total loans for each member.
- Uses `LEFT JOIN` to include members without loans.

## How to execute in MySQL Workbench

1. Open MySQL Workbench.
2. Select the `library_db` database.
3. Open a new SQL tab.
4. Paste the complete script.
5. Execute the queries one by one or run the entire script.
6. Check the result grid for each assignment.

## Expected learning outcomes

- Practised scalar subqueries to calculate average loan counts.
- Used `EXISTS` to identify members with active loans.
- Implemented correlated subqueries to retrieve each member's latest loan.
- Used `WITH` clauses to create Common Table Expressions.
- Rewrote reports using CTEs.
- Combined subqueries with JOINs, aggregate functions and filtering.

## Conclusion

Completed the SQL subquery exercises using scalar subqueries, EXISTS, correlated subqueries and Common Table Expressions. These concepts help retrieve and analyse related information efficiently in database applications.