# W5D1 – S2-T16: SQL Aggregates & Grouping
## Foundation / Learning Task

### 1. Objective

To understand the basic concepts of SQL aggregate functions and grouping, and learn how to summarize, calculate, and analyze data stored in database tables.

### 2. Introduction to SQL Aggregate Functions

Aggregate functions perform calculations on multiple rows and return a single result.

The commonly used SQL aggregate functions are:

| Function | Description |
|---|---|
| COUNT() | Counts the number of records. |
| SUM() | Calculates the total of numeric values. |
| AVG() | Calculates the average value. |
| MIN() | Returns the minimum value. |
| MAX() | Returns the maximum value. |

### 3. COUNT() Function

The `COUNT()` function is used to count the number of records in a table.

```sql
-- Count all books
SELECT COUNT(*) AS total_books
FROM books;

-- Count books with a published year
SELECT COUNT(published_year) AS books_with_year
FROM books;
```

**Key Point:** `COUNT(*)` counts all rows, whereas `COUNT(column_name)` ignores NULL values in that column.

### 4. SUM() Function

The `SUM()` function calculates the total of a numeric column.

```sql
-- Calculate total product sales
SELECT SUM(quantity) AS total_quantity
FROM sales;
```

**Purpose:** Helps calculate total quantities, revenue, and sales amounts.

### 5. AVG() Function

The `AVG()` function calculates the average value of a numeric column.

```sql
-- Calculate average book publication year
SELECT AVG(published_year) AS average_year
FROM books;
```

**Purpose:** Helps calculate average sales, prices, and other numeric values.

### 6. MIN() and MAX() Functions

- `MIN()` returns the smallest value.
- `MAX()` returns the largest value.

```sql
-- Find the earliest publication year
SELECT MIN(published_year) AS earliest_year
FROM books;

-- Find the latest publication year
SELECT MAX(published_year) AS latest_year
FROM books;
```

### 7. GROUP BY Clause

The `GROUP BY` clause groups rows that have the same values in specified columns.

It is commonly used with aggregate functions to calculate summaries for each group.

**Example:**

```sql
-- Count books published in each year
SELECT published_year, COUNT(*) AS total_books
FROM books
GROUP BY published_year;
```

**Purpose:** Displays the number of books for each publication year.

### 8. HAVING Clause

The `HAVING` clause filters grouped results based on aggregate conditions.

Unlike `WHERE`, which filters individual rows before grouping, `HAVING` filters groups after aggregation.

**Example:**

```sql
-- Display publication years having more than one book
SELECT published_year, COUNT(*) AS total_books
FROM books
GROUP BY published_year
HAVING COUNT(*) > 1;
```

### 9. Difference Between WHERE and HAVING

| WHERE | HAVING |
|---|---|
| Filters individual rows. | Filters grouped results. |
| Applied before GROUP BY. | Applied after GROUP BY. |
| Commonly used with normal conditions. | Commonly used with aggregate conditions. |
| Does not normally filter using aggregate functions directly. | Can filter using aggregate functions. |

### 10. Using ORDER BY with GROUP BY

The `ORDER BY` clause sorts the grouped results.

```sql
-- Display books grouped by publication year
-- in descending order of book count
SELECT published_year, COUNT(*) AS total_books
FROM books
GROUP BY published_year
ORDER BY total_books DESC;
```

### 11. Practical Example in RET-CP-02 POS Application

SQL aggregate functions and grouping are useful for generating sales reports in a Point-of-Sale application.

Examples:

- `COUNT()` – Count the total number of transactions.
- `SUM()` – Calculate total sales revenue.
- `AVG()` – Calculate average transaction value.
- `MIN()` – Find the lowest transaction amount.
- `MAX()` – Find the highest transaction amount.
- `GROUP BY` – Calculate sales for each product or category.
- `HAVING` – Display product categories that meet a particular sales condition.

**Example:**

```sql
-- Calculate total sales for each product
SELECT product_id, SUM(quantity) AS total_quantity
FROM sale_items
GROUP BY product_id;
```

### 12. SQL Query Execution Order

The logical processing order of a typical grouped SELECT query is:

1. FROM – Select the source table.
2. WHERE – Filter individual records.
3. GROUP BY – Group records.
4. HAVING – Filter groups.
5. SELECT – Calculate and display results.
6. ORDER BY – Sort the results.
7. LIMIT – Restrict the number of results.

### 13. Key Learnings

- Understood the purpose of SQL aggregate functions.
- Learned how to use COUNT(), SUM(), AVG(), MIN(), and MAX().
- Understood how GROUP BY organizes records into groups.
- Learned how HAVING filters grouped results.
- Identified the difference between WHERE and HAVING.
- Understood how ORDER BY sorts aggregate results.
- Learned how aggregate functions support POS sales reports and business analysis.

### 14. Conclusion

SQL Aggregate Functions and Grouping are important for summarizing and analyzing database information. These concepts help generate meaningful reports, calculate sales totals, analyze product performance, and support business decisions in real-world applications.

**Task:** W5D1 – S2-T16  
**Topic:** SQL Aggregates & Grouping  
**Task Type:** Foundation / Learning Task