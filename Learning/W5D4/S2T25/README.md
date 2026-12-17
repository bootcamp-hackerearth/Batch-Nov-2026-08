# S2-T25 – SQLAlchemy ORM Models & CRUD in Flask

**Sprint:** 2  
**Week:** W5D4  
**Day:** 24  
**Task:** Foundation / Learning Task

## 1. Objective

Understand SQLAlchemy ORM Models and CRUD operations in Flask, and learn how they are applied in the RET-CP-02 POS project.

## 2. What is SQLAlchemy ORM?

SQLAlchemy is a Python library used to interact with relational databases.

ORM stands for Object Relational Mapper.

It allows developers to work with database tables using Python classes and objects instead of writing SQL queries for every operation.

### Simple mapping

| Database | Python |
|---|---|
| Table | Class |
| Row | Object |
| Column | Attribute |
| Database operation | Object operation |

## 3. Why is SQLAlchemy ORM used?

- Simplifies database operations.
- Reduces repetitive SQL queries.
- Connects Python classes with database tables.
- Supports relationships between tables.
- Makes application code easier to maintain.
- Integrates with Flask applications.

## 4. Important Key Terms

| Term | Meaning |
|---|---|
| ORM | Maps database tables to Python objects |
| Model | Python class representing a database table |
| Column | Represents a table field |
| Primary Key | Uniquely identifies a record |
| Foreign Key | Connects two database tables |
| Relationship | Defines a connection between ORM models |
| Session | Manages database operations |
| Query | Retrieves database records |
| Commit | Saves database changes |
| Rollback | Cancels uncommitted changes |

## 5. What is a SQLAlchemy Model?

A model is a Python class representing a database table.

Example:

```python
from sqlalchemy import Column, Integer, String
from pos.database.connection import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    price = Column(Integer)
```

Explanation:

- `Product` is the model class.
- `Base` is the SQLAlchemy declarative base.
- `__tablename__` specifies the database table name.
- `id` is the primary key.
- `name` and `price` are table columns.

## 6. What is CRUD?

CRUD represents four basic database operations.

### Create

Adds a new record.

```python
product = Product(name="Rice", price=60)
db.session.add(product)
db.session.commit()
```

### Read

Retrieves existing records.

```python
products = Product.query.all()
```

### Update

Modifies an existing record.

```python
product = Product.query.get(1)

if product:
    product.price = 70
    db.session.commit()
```

### Delete

Removes an existing record.

```python
product = Product.query.get(1)

if product:
    db.session.delete(product)
    db.session.commit()
```

## 7. Database Session

A SQLAlchemy session manages communication between Python objects and the database.

Important methods:

- `db.session.add()` – Adds an object to the session.
- `db.session.commit()` – Saves changes.
- `db.session.rollback()` – Cancels pending changes.
- `db.session.delete()` – Marks an object for deletion.

## 8. Flask and SQLAlchemy Workflow

1. Client sends an HTTP request.
2. Flask receives the request.
3. API route validates the input.
4. SQLAlchemy model represents the data.
5. Database session performs the operation.
6. Database stores or retrieves the information.
7. Flask returns a JSON response.

## 9. Application in RET-CP-02 POS

SQLAlchemy ORM is used to represent POS database entities.

| Model | Purpose |
|---|---|
| Transaction | Stores transaction details |
| TransactionLine | Stores products and quantities |
| Tender | Stores payment details |
| ReturnLine | Stores returned item details |

### Practical example: Creating a POS transaction

1. Cashier submits transaction details.
2. Flask receives the request.
3. API validates the transaction.
4. SQLAlchemy creates a Transaction object.
5. The object is added using `db.session.add()`.
6. Changes are saved using `db.session.commit()`.
7. Flask returns the transaction response.

## 10. Important Project Files

| File | Purpose |
|---|---|
| `pos/database/connection.py` | Database connection and session setup |
| `pos/database/models.py` | Database model definitions |
| `pos/api/transactions.py` | Transaction API endpoints |
| `pos/domain/models.py` | POS domain models |

## 11. Important Viva Questions

**Q1. What is SQLAlchemy?**

SQLAlchemy is a Python library used to interact with relational databases.

**Q2. What is ORM?**

ORM maps database tables to Python classes and rows to Python objects.

**Q3. What is a model?**

A model is a Python class representing a database table.

**Q4. What is CRUD?**

CRUD means Create, Read, Update, and Delete.

**Q5. What is a primary key?**

A primary key uniquely identifies each database record.

**Q6. What is a foreign key?**

A foreign key connects one database table to another.

**Q7. What is `commit()`?**

It saves pending database changes permanently.

**Q8. What is `rollback()`?**

It cancels pending uncommitted database changes.

**Q9. What is the difference between Flask and SQLAlchemy?**

Flask handles HTTP requests and responses, while SQLAlchemy manages database operations.

**Q10. Why use ORM?**

ORM makes database operations easier to write, organize, and maintain using Python.

## 12. Learning Summary

In this task, I learned:

- The meaning and purpose of SQLAlchemy ORM.
- How Python classes represent database tables.
- The purpose of primary keys and foreign keys.
- The four CRUD operations.
- How SQLAlchemy sessions manage database changes.
- How Flask routes interact with SQLAlchemy.
- How ORM concepts apply to POS transactions, transaction lines, tenders, and returns.

## 13. Completion Status

- [x] Read the topic overview.
- [x] Identified important terms and features.
- [x] Prepared beginner-friendly notes.
- [x] Connected concepts with RET-CP-02 POS.
- [ ] Discussed the flow with pod/trainer.
- [ ] Saved notes in the repository or OneNote.

**Expected Outcome:** Understand the purpose of SQLAlchemy ORM models, CRUD operations, database sessions, and their connection to Flask and the RET-CP-02 POS project.
