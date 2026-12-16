# S2-T17 – SQL Aggregates & Grouping

## Objective
To practice SQL aggregate functions, grouping, filtering grouped data, and conditional expressions using the `library_db` database.

## Database
- Database: `library_db`
- Tables used: `books`, `members`, `loans`

## Concepts Covered
- `COUNT()` – Counts records.
- `SUM()` – Calculates the total of numeric values.
- `AVG()` – Calculates the average value.
- `MIN()` – Finds the minimum value.
- `MAX()` – Finds the maximum value.
- `GROUP BY` – Groups records with the same values.
- `HAVING` – Filters grouped results.
- `CASE` – Classifies records based on conditions.
- Subqueries – Uses the result of one query inside another query.

## Queries Implemented

| Query | Description |
|---|---|
| 1 | Count total books |
| 2 | Count total members |
| 3 | Count total loan records |
| 4 | Find earliest and latest loan dates |
| 5 | Calculate average loan duration |
| 6 | Count books grouped by author |
| 7 | Find members with more than one loan |
| 8 | Classify loans based on return status |
| 9 | Classify loans as Returned, On Time, or Overdue |
| 10 | Count loans grouped by status |

## Important Assumption
The `loans` table does not contain a `due_date` column. Therefore, a 14-day return period is assumed for classifying loans as On Time or Overdue.

This is an assignment assumption, not a confirmed library policy.

## Execution

Open MySQL and select the database:

```sql
USE library_db;
```

Execute the SQL file:

```sql
SOURCE C:/Users/gokul/OneDrive/Desktop/UST/Sprint 2/Batch-Nov-2026-08/Learning/W5D1/S2T17/aggregates.sql;
```

## Result
All 10 SQL queries were executed successfully.

The queries demonstrated aggregate calculations, grouping, filtering with `HAVING`, conditional classification using `CASE`, and grouping results from a subquery.