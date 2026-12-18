# W5D5 – S2-T28: Flask-Migrate & Sprint 2 Project Completion – Foundation / Learning Task

## Objective
Understand Flask-Migrate and database migration concepts, and learn how to manage database schema changes safely in a Flask application. Review the Sprint 2 implementation and prepare for project completion.

## 1. What is Flask-Migrate?

Flask-Migrate is a Flask extension that manages database schema changes using Alembic.

It helps developers update database tables whenever application models change, without manually recreating the entire database.

### Why Flask-Migrate is Needed
- Manages database schema changes.
- Tracks changes to SQLAlchemy models.
- Preserves existing database records during supported migrations.
- Maintains migration history.
- Helps keep development and production databases consistent.

## 2. What is Database Migration?

Database migration is the process of modifying an existing database structure when application requirements change.

Examples:
- Adding a new column to a table.
- Removing an unnecessary column.
- Changing a column's data type.
- Creating a new table.
- Adding primary key and foreign key constraints.
- Modifying relationships between tables.

## 3. Flask-Migrate Setup

### Install Required Packages

```bash
pip install Flask-Migrate
```

### Initialize Flask-Migrate

```python
from flask_migrate import Migrate
from extensions import db

migrate = Migrate(app, db)
```

### Configure Database

Ensure that the Flask application has a valid SQLAlchemy database connection string and that all models are imported before migration commands run.

## 4. Important Flask-Migrate Commands

| Command | Purpose |
|---|---|
| `flask db init` | Creates the migrations directory |
| `flask db migrate -m "message"` | Generates a migration based on model changes |
| `flask db upgrade` | Applies pending migrations to the database |
| `flask db downgrade` | Reverts the most recent migration |
| `flask db history` | Displays migration history |
| `flask db current` | Shows the current database migration revision |
| `flask db heads` | Displays the latest migration revisions |

## 5. Migration Workflow

1. Update the SQLAlchemy model.
2. Run `flask db migrate` to generate a migration script.
3. Review the generated migration script.
4. Run `flask db upgrade` to apply the changes.
5. Verify the updated database structure.
6. Test the affected API endpoints.

**Important:** Always review generated migration scripts before applying them. Back up important data before performing destructive schema changes.

## 6. Difference Between `db.create_all()` and Flask-Migrate

| `db.create_all()` | Flask-Migrate |
|---|---|
| Creates tables that do not exist. | Manages database schema changes. |
| Does not update existing tables when models change. | Generates and applies schema migrations. |
| Suitable for simple initial setups. | Suitable for ongoing application development. |
| Does not maintain migration history. | Maintains migration history. |

## 7. Sprint 2 Project Completion

Sprint 2 focuses on completing and validating the RET-CP-02 POS and in-store transaction management project.

### Completion Activities
- Review all implemented API endpoints.
- Verify SQLAlchemy ORM models and relationships.
- Check database constraints and foreign keys.
- Complete pending acceptance tests.
- Validate positive and negative test scenarios.
- Fix identified defects.
- Verify database consistency.
- Update project documentation and testing results.

## 8. Important POS Project Concepts to Review

- SQL JOINs and subqueries.
- Aggregation, GROUP BY, and HAVING.
- SQLAlchemy ORM models and relationships.
- CRUD operations using Flask.
- Database migrations using Flask-Migrate.
- Transaction handling and rollback.
- API validation and error handling.
- Automated acceptance testing.

## 9. Best Practices

- Keep SQLAlchemy models consistent with the database schema.
- Use migrations instead of manually recreating tables.
- Review migration scripts before execution.
- Maintain database backups.
- Use environment variables for database credentials.
- Handle database exceptions with rollback.
- Test APIs after every schema change.
- Keep migration scripts and project documentation under version control.

## 10. Practical Learning Exercise

The following commands demonstrate a basic Flask-Migrate workflow.

**Step 1: Install Flask-Migrate**

```bash
pip install Flask-Migrate
```

**Step 2: Configure Flask-Migrate in the application**

```python
from flask_migrate import Migrate
from extensions import db

migrate = Migrate(app, db)
```

**Step 3: Initialize migrations**

```bash
flask --app app db init
```

**Step 4: Generate the initial migration**

```bash
flask --app app db migrate -m "Initial database migration"
```

**Step 5: Apply the migration**

```bash
flask --app app db upgrade
```

**Step 6: Verify migration status**

```bash
flask --app app db current
flask --app app db history
```

*Note: Run the initialization command only once per project. If the database already contains tables, inspect the existing schema and migration state before applying an initial migration. Do not blindly apply migrations to an existing database.*

## Expected Outcome

- Understand Flask-Migrate and Alembic.
- Understand how database migrations work.
- Know how to generate, review, and apply migrations.
- Understand the difference between `db.create_all()` and Flask-Migrate.
- Review the Sprint 2 POS project implementation.
- Be prepared to complete the remaining project tasks and acceptance tests.

## Conclusion

Flask-Migrate provides a structured way to manage database schema changes in Flask applications. Understanding migrations, reviewing the Sprint 2 implementation, and validating acceptance tests help ensure that the RET-CP-02 POS application is consistent, reliable, and ready for completion.