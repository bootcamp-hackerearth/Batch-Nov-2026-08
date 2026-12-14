# W4D2 – Blueprints & the App Factory

**Task:** S2-T04 – Foundation / Learning Task  
**Project:** RET-CP-02 POS

## 1. What is a Blueprint?

A Blueprint is a Flask feature used to organize related routes into separate files.

For example, a POS application can have separate Blueprints for sales, products, returns and transactions.

**Why is it used?**
- Keeps code organized.
- Avoids putting all routes in one file.
- Makes the application easier to maintain.
- Supports modular development.

## 2. What is an App Factory?

An App Factory is a function that creates and returns a Flask application.

The commonly used function name is `create_app()`.

Example:

```python
from flask import Flask

def create_app():
    app = Flask(__name__)
    return app
```

**Why is it used?**
- Makes application creation reusable.
- Helps configure the application.
- Makes testing easier.
- Supports registering multiple Blueprints.

## 3. Blueprint Registration

We use `register_blueprint()` to connect a Blueprint to the Flask application.

Example:

```python
app.register_blueprint(sales_bp)
```

We can also use `url_prefix` to group API URLs.

Example:

```python
app.register_blueprint(
    sales_bp,
    url_prefix="/api/sales"
)
```

## 4. How They Work Together

1. The `create_app()` function creates the Flask application.
2. Blueprints are imported.
3. Blueprints are registered with the application.
4. Flask makes their routes available.
5. Incoming requests are handled by the appropriate route.

## 5. Application in RET-CP-02 POS

Our POS application has different functional areas, such as sales, products, returns and transactions.

We can use separate Blueprints to organize their API routes.

The App Factory can create the Flask application and register these Blueprints in one place.

This makes the POS application easier to maintain and extend.

## 6. Important Terms

| Term | Meaning |
|---|---|
| Flask | Python web framework |
| Blueprint | Group of related routes |
| App Factory | Function that creates Flask app |
| create_app() | Application creation function |
| register_blueprint() | Registers a Blueprint |
| url_prefix | Common URL prefix |
| Route | URL handled by a function |

## 7. Five Points to Explain to the Trainer

1. Blueprint is used to organize related Flask routes.
2. App Factory creates the Flask application using a function.
3. `create_app()` is a commonly used App Factory function.
4. `register_blueprint()` connects routes to the main application.
5. In RET-CP-02, Blueprints can separate POS modules such as sales, products and returns.

## 8. Doubts to Clarify

- What is the difference between a Blueprint and a Flask application?
- Why do we use `create_app()` instead of creating the app globally?
- Where should Blueprint registration happen?
- How do we test an application created using an App Factory?

**Status:** Foundation notes prepared.