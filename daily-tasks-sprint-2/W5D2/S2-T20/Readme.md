# W5D2 – SQL JOINs
## S2-T20 – Guided Hands-on Task

**File name:** `joins.sql`

**Database:** `library_db`

```sql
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
```

## Explanation of the tasks

1. **INNER JOIN:** Combines loans with members and books to display complete borrowing details.
2. **LEFT JOIN with IS NULL:** Finds members who do not have any matching loan records.
3. **SELF JOIN:** Joins the books table with itself to find pairs of books written by the same author. `b1.book_id < b2.book_id` avoids duplicate pairs and matching a book with itself.
4. **Four-table report:** Requires the fourth table and its relationship with the existing tables.

## How to execute

1. Open MySQL Workbench.
2. Open a new SQL tab.
3. Paste the `joins.sql` script.
4. Execute Tasks 1, 2 and 3 separately.
5. Check the result grids.

## Expected learning outcomes

- Learned to combine three related tables using INNER JOIN.
- Identified members without loans using LEFT JOIN and IS NULL.
- Used SELF JOIN to compare records within the same table.
- Practised table aliases and JOIN conditions.
- Understood how multiple tables can be combined to generate reports.

## Conclusion

SQL JOINs help retrieve related information from multiple tables. These exercises demonstrate how INNER JOIN, LEFT JOIN and SELF JOIN can be used to retrieve meaningful information from a library database.