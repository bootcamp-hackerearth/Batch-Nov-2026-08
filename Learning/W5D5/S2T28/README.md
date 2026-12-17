# S2-T28 – W5D5
## Flask-Migrate & Sprint 2 Project Completion

### Objective
Understand Flask-Migrate, Alembic, SQLAlchemy migrations, and the activities involved in completing Sprint 2.

### What is Flask-Migrate?
Flask-Migrate is a Flask extension used to manage database schema changes. It uses Alembic to create and apply migration scripts.

### Why is it used?
- To manage database structure changes.
- To add or remove database columns and tables.
- To maintain migration history.
- To apply database changes consistently.
- To support database rollback when required.

### Important Concepts
1. Flask-Migrate – Flask database migration extension.
2. Alembic – Migration engine.
3. SQLAlchemy – Python ORM and SQL toolkit.
4. Migration – Recorded database structure change.
5. Revision – Unique migration version.
6. Upgrade – Apply migration.
7. Downgrade – Reverse migration.

### Important Commands
```bash
pip install Flask-Migrate
flask db init
flask db migrate -m "Add cashier column"
flask db upgrade
flask db downgrade
```

### RET-CP-02 Practical Example
If the POS transaction table needs a new `cashier_id` column, Flask-Migrate can generate a migration script and apply the change without manually recreating the table.

### Sprint 2 Completion
- Review completed user stories.
- Verify API and database integration.
- Execute unit and integration tests.
- Check error handling and validation.
- Update documentation.
- Commit and push project changes.
- Prepare the final demonstration.

### What I Understood
Flask-Migrate helps manage database structure changes. SQLAlchemy represents database tables as Python models, and Alembic maintains migration history. These concepts help maintain the POS database as project requirements change.

### Doubts to Discuss with Trainer
1. Is Flask-Migrate already configured in RET-CP-02?
2. Which POS database tables need migration support?
3. Should migration scripts be committed to the repository?
4. What is the final Sprint 2 demonstration and completion checklist?

### Conclusion
I understood the purpose of Flask-Migrate, Alembic, migration commands, and how database migration supports the RET-CP-02 POS application. I also understood the major activities involved in Sprint 2 completion.