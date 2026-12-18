# S2-T29 – Flask-Migrate & Sprint 2 Project Completion

## 1. What is Flask-Migrate?

Flask-Migrate is a Flask extension used to manage database structure changes.

It uses Alembic internally to create and apply migration scripts.

**Why do we use it?**
- To add new columns to database tables.
- To modify existing database structures.
- To maintain migration history.
- To apply database changes without manually recreating tables.

## 2. Important Commands

| Command | Purpose |
|---|---|
| `flask db init` | Initialize migration repository |
| `flask db migrate` | Generate migration script |
| `flask db upgrade` | Apply database changes |
| `flask db downgrade` | Reverse the latest migration |

## 3. Practical Example – RET-CP-02 POS

Suppose our POS transaction table currently contains:

- Transaction ID
- Store ID
- Till ID
- Grand Total

Now the business asks us to add a new column called `cashier_id`.

Instead of manually changing the database, we can use Flask-Migrate.

**Step 1:** Add the new column to the SQLAlchemy model.

```python
cashier_id = db.Column(db.String(50))
```

**Step 2:** Generate the migration.

```bash
flask db migrate -m "Add cashier id"
```

**Step 3:** Apply the migration.

```bash
flask db upgrade
```

Now the database contains the new `cashier_id` column.

## 4. What is `.env`?

A `.env` file stores configuration and secret values separately from Python code.

Example:

```env
SECRET_KEY=my-secret-key
DATABASE_URL=sqlite:///pos_transactions.db
```

We create `.env.example` to show which environment variables are required without exposing real secrets.

The `.env` file should not be uploaded to GitHub.


## 7. Learning Summary

I learned that Flask-Migrate helps manage database structure changes. I understood the basic migration commands, environment variables, and the activities required to complete the RET-CP-02 POS project.

**Conclusion:** These concepts help maintain the POS database and prepare the application for future changes.