# W5D4 – SQLAlchemy ORM Models & CRUD in Flask
## S2-T25 – Foundation / Learning Task

## 1. Objective

Understand SQLAlchemy ORM Models and CRUD operations in Flask in simple steps. Learn how to connect Flask with a database, create models and perform database operations using Python instead of writing SQL queries manually.

## 2. What is SQLAlchemy?

SQLAlchemy is a Python library used to communicate with relational databases such as MySQL, SQLite and PostgreSQL.

It allows developers to perform database operations using Python classes and objects instead of writing SQL queries for every operation.

**Example:**

Instead of writing:

```sql
SELECT * FROM products;
```

We can use SQLAlchemy:

```python
products = Product.query.all()
```

## 3. What is ORM?

ORM stands for Object Relational Mapping.

It connects Python classes with database tables.

- Python class represents a database table.
- Class attributes represent table columns.
- Class objects represent individual records.
- Python methods perform database operations.

**Example:**

| Python / ORM | Database |
|---|---|
| Class `Product` | `products` table |
| Attribute `name` | `name` column |
| Attribute `price` | `price` column |
| Product object | One database record |

## 4. What is Flask-SQLAlchemy?

Flask-SQLAlchemy is an extension that integrates SQLAlchemy with Flask applications.

It helps developers:
- Connect Flask applications to databases.
- Define database models.
- Insert and retrieve records.
- Update and delete records.
- Manage database sessions.

**Installation:**

```bash
pip install Flask Flask-SQLAlchemy
```

## 5. Configuring SQLAlchemy in Flask

First, create an `extensions.py` file.

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
```

Next, configure the database connection inside the Flask application.

```python
from flask import Flask
from extensions import db

def create_app():
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///store.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    return app
```

**Explanation:**
- `SQLALCHEMY_DATABASE_URI` specifies the database connection.
- `SQLALCHEMY_TRACK_MODIFICATIONS` disables unnecessary modification tracking.
- `db.init_app(app)` connects SQLAlchemy with the Flask application.

## 6. What is a SQLAlchemy Model?

A model is a Python class that represents a database table.

**Example: Product Model**

```python
from extensions import db

class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=0)
```

**Explanation:**

| Model Code | Meaning |
|---|---|
| `db.Model` | Base class for database models |
| `__tablename__` | Specifies the table name |
| `db.Integer` | Integer data type |
| `db.String(100)` | String with maximum length 100 |
| `primary_key=True` | Defines the primary key |
| `nullable=False` | Does not allow NULL values |
| `default=0` | Sets a default value |

## 7. What is CRUD?

CRUD represents the four basic database operations.

- **Create:** Insert new records.
- **Read:** Retrieve existing records.
- **Update:** Modify existing records.
- **Delete:** Remove records.

## 8. CRUD Operations Using SQLAlchemy

### 8.1 Create – Insert a Record

```python
product = Product(
    name="Keyboard",
    price=750.00,
    quantity=10
)

db.session.add(product)
db.session.commit()
```

**Explanation:**
- Creates a new Product object.
- `db.session.add()` adds the object to the session.
- `db.session.commit()` saves the changes to the database.

### 8.2 Read – Retrieve Records

Retrieve all products:

```python
products = Product.query.all()
```

Retrieve a product by ID:

```python
product = db.session.get(Product, 1)
```

Filter products:

```python
products = Product.query.filter_by(name="Keyboard").all()
```

### 8.3 Update – Modify a Record

```python
product = db.session.get(Product, 1)

if product:
    product.price = 850.00
    db.session.commit()
```

**Explanation:**
- Finds the product using its primary key.
- Updates the price.
- Saves the changes using `commit()`.

### 8.4 Delete – Remove a Record

```python
product = db.session.get(Product, 1)

if product:
    db.session.delete(product)
    db.session.commit()
```

**Explanation:**
- Retrieves the product.
- Deletes it from the session.
- Commits the deletion to the database.

## 9. Flask CRUD API Example

Flask routes can be used to expose CRUD operations through HTTP endpoints.

| HTTP Method | Endpoint | Operation |
|---|---|---|
| POST | `/products` | Create a product |
| GET | `/products` | Retrieve all products |
| GET | `/products/<id>` | Retrieve one product |
| PUT | `/products/<id>` | Update a product |
| DELETE | `/products/<id>` | Delete a product |

Example:

```python
from flask import request, jsonify
from extensions import db
from models import Product

@app.route("/products", methods=["GET"])
def get_products():
    products = Product.query.all()

    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "price": p.price,
            "quantity": p.quantity
        }
        for p in products
    ])
```

This route retrieves all product records and returns them as JSON.

## 10. Important SQLAlchemy Methods

| Method | Purpose |
|---|---|
| `db.session.add()` | Add one object |
| `db.session.add_all()` | Add multiple objects |
| `db.session.commit()` | Save changes |
| `db.session.rollback()` | Undo uncommitted changes |
| `db.session.delete()` | Delete an object |
| `Model.query.all()` | Retrieve all records |
| `Model.query.filter_by()` | Filter records |
| `db.session.get()` | Retrieve a record using its primary key |

## 11. Database Session and Transactions

A database session manages changes made to database objects.

Important methods:

- `add()` – Adds an object to the session.
- `commit()` – Saves pending changes.
- `rollback()` – Cancels uncommitted changes.
- `delete()` – Marks an object for deletion.

**Example:**

```python
try:
    product = Product(
        name="Mouse",
        price=450.00,
        quantity=20
    )

    db.session.add(product)
    db.session.commit()

except Exception:
    db.session.rollback()
    raise
```

Using rollback helps maintain database consistency when an error occurs.

## 12. SQLAlchemy in RET-CP-02 POS Application

SQLAlchemy ORM can be used in the POS application to manage database records.

Examples:

- **Products:** Store product names, prices and stock quantities.
- **Stores:** Manage store information.
- **Tills:** Store till details.
- **Transactions:** Save completed sales.
- **Transaction Items:** Store products and quantities in each sale.
- **Returns:** Maintain product return records.
- **Payments:** Store payment and tender details.

Models help organize database tables and make application development easier.

## 13. Key Learnings

- Understood the meaning of ORM and SQLAlchemy.
- Learned how Flask-SQLAlchemy connects Flask with a database.
- Understood how Python classes represent database tables.
- Learned how to define models, columns and constraints.
- Practised Create, Read, Update and Delete operations.
- Understood database sessions, commit and rollback.
- Learned how CRUD operations can be exposed through Flask API endpoints.
- Understood how SQLAlchemy can be applied to the RET-CP-02 POS application.

## 14. Conclusion

SQLAlchemy ORM makes database operations easier by allowing developers to work with Python classes and objects instead of writing SQL queries manually. Flask-SQLAlchemy integrates ORM functionality into Flask applications and supports CRUD operations. These concepts provide a foundation for implementing database models and APIs in the RET-CP-02 project.