# S2-T11 – SQL DDL Guided Hands-on Task

## Objective
To create a Library database using MySQL and understand SQL DDL commands and constraints.

## Database
`library_db`

## Tables Created
1. **books** – Stores book details.
2. **members** – Stores member details.
3. **loans** – Stores book borrowing details.

## Constraints Used
- PRIMARY KEY
- FOREIGN KEY
- UNIQUE
- NOT NULL
- CHECK
- AUTO_INCREMENT

## Validation
Tested invalid records to verify:
- Duplicate member email is rejected.
- Negative published year is rejected.
- Return date earlier than loan date is rejected.
- Invalid book ID is rejected.

## Files
- `schema.sql` – Contains database and table creation queries.

## How to Run
```bash
mysql -u root -p < schema.sql
```

**Note:** Run this script against a fresh database because the tables already exist in the original database.
