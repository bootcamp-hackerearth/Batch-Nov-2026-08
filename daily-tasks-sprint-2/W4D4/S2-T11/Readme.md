# W4D4 – S2-T11: SQL DDL – Databases, Tables & Constraints

## 1. Objective

To understand and implement SQL DDL operations by creating a library database with related tables, defining primary and foreign keys, applying UNIQUE and CHECK constraints, and testing invalid data insertions.

## 2. Tools Used

- MySQL Server
- MySQL Workbench
- SQL

## 3. Database Creation

Created a database named `library_db` and selected it using:

```sql
CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;
```

## 4. Table Creation

Created the following three tables:

### Books Table

Stores information about books.

- `book_id` – Primary key with AUTO_INCREMENT.
- `title` – Book title (NOT NULL).
- `author` – Author name (NOT NULL).
- `isbn` – Unique ISBN number.
- `published_year` – Publication year with a CHECK constraint.

### Members Table

Stores library member information.

- `member_id` – Primary key with AUTO_INCREMENT.
- `member_name` – Member name (NOT NULL).
- `email` – Unique email address.
- `phone` – Member contact number.

### Loans Table

Stores book borrowing and return information.

- `loan_id` – Primary key with AUTO_INCREMENT.
- `book_id` – Foreign key referencing the books table.
- `member_id` – Foreign key referencing the members table.
- `loan_date` – Date when the book was borrowed.
- `return_date` – Return date with a CHECK constraint.

## 5. Constraints Implemented

| Constraint | Purpose |
|---|---|
| PRIMARY KEY | Uniquely identifies each record. |
| FOREIGN KEY | Maintains relationships between tables. |
| NOT NULL | Prevents missing required values. |
| UNIQUE | Prevents duplicate ISBNs and email addresses. |
| CHECK | Validates publication years and return dates. |
| AUTO_INCREMENT | Automatically generates ID values. |

## 6. Table Relationships

- The `loans` table references the `books` table through `book_id`.
- The `loans` table references the `members` table through `member_id`.
- These foreign keys maintain referential integrity between the tables.

## 7. Constraint Testing

Tested invalid INSERT statements to verify constraint enforcement:

1. Attempted to insert a duplicate ISBN into the books table.
2. Attempted to insert a duplicate email into the members table.
3. Attempted to insert an invalid publication year.
4. Attempted to insert a return date earlier than the loan date.

The expected result for each test was a MySQL constraint error, preventing invalid data from being inserted.

## 8. Verification

Used the following SQL commands to verify the database and table structures:

```sql
SHOW TABLES;

DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;

SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;
```

Also used `SHOW CREATE TABLE` to inspect table definitions and constraints.

## 9. Files Created

- `schema.sql` – Contains database creation, table definitions, keys, constraints, and sample SQL statements.
- `README.md` – Documents the implementation and concepts covered in the task.

## 10. Key Learnings

- Understood SQL DDL commands for creating databases and tables.
- Learned how to define primary keys and foreign keys.
- Implemented UNIQUE and CHECK constraints.
- Understood how constraints maintain data accuracy and integrity.
- Practised testing invalid insertions in MySQL.

## 11. Conclusion

Successfully worked on the SQL DDL guided hands-on task by designing a library database with three related tables, implementing keys and constraints, and verifying database structure and data validation.

**Task:** W4D4 – S2-T11  
**Topic:** SQL DDL – Databases, Tables & Constraints