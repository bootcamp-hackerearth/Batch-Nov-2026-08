# W4D2 – S2-T06: Blueprints & the App Factory – RET-CP-02 Project Task

## Objective

Create two MySQL tables named `txn_line` and `tender` using the transaction data definitions provided in the RET-CP-02 project data section. Implement their corresponding SQLAlchemy models with the required primary keys, foreign keys, and constraints.

## 1. Database Setup

- Connect to the MySQL database used by the RET-CP-02 project.
- Select the project database.
- Review the data section of the RET-CP-02 specification.
- Identify the required columns, data types, primary keys, foreign keys, and constraints for both tables.

## 2. Create MySQL Table – `txn_line`

The `txn_line` table stores individual product lines associated with a POS transaction.

### Requirements
- Define the transaction line identifier as specified in the project data section.
- Include the transaction reference as a foreign key to the `txn` table.
- Include the product reference as a foreign key if specified.
- Define quantity, price, discount, and other required fields according to the specification.
- Apply NOT NULL, UNIQUE, DEFAULT, and CHECK constraints wherever specified.

### SQLAlchemy Model

Create a model named `TxnLine` corresponding to the `txn_line` table.

```python
from extensions import db

class TxnLine(db.Model):
    __tablename__ = "txn_line"

    # Define columns according to the RET-CP-02 data section.
    # Example:
    # txn_line_id = db.Column(db.Integer, primary_key=True)
    # txn_id = db.Column(db.Integer, db.ForeignKey("txn.txn_id"), nullable=False)
```

## 3. Create MySQL Table – `tender`

The `tender` table stores payment or tender details associated with POS transactions.

### Requirements
- Define the tender identifier as specified in the project data section.
- Include the transaction reference as a foreign key to the `txn` table.
- Define tender type, amount, payment reference, and other required fields according to the specification.
- Apply the required primary key and foreign key constraints.
- Configure NOT NULL, UNIQUE, DEFAULT, and CHECK constraints wherever specified.

### SQLAlchemy Model

Create a model named `Tender` corresponding to the `tender` table.

```python
from extensions import db

class Tender(db.Model):
    __tablename__ = "tender"

    # Define columns according to the RET-CP-02 data section.
    # Example:
    # tender_id = db.Column(db.Integer, primary_key=True)
    # txn_id = db.Column(db.Integer, db.ForeignKey("txn.txn_id"), nullable=False)
```

## 4. Database Relationships

The two tables are associated with the main `txn` table.

- One transaction can contain multiple transaction lines.
- One transaction can contain multiple tender records.
- Each transaction line belongs to a transaction.
- Each tender record belongs to a transaction.

Conceptual relationship:

```text
txn
 ├── txn_line
 └── tender
```

If relationships are required in the ORM, configure them using SQLAlchemy `db.relationship()` and matching foreign keys.

## 5. Database Verification

After creating both tables, execute the following SQL commands in MySQL Workbench.

```sql
USE library_db;

DESCRIBE txn_line;
DESCRIBE tender;

SHOW CREATE TABLE txn_line;
SHOW CREATE TABLE tender;
```

Verify:
- All required columns exist.
- Primary keys are configured correctly.
- Foreign keys reference the correct parent tables.
- Required fields are NOT NULL.
- UNIQUE, DEFAULT, and CHECK constraints match the specification.

*Use the actual RET-CP-02 project database name instead of `library_db` if your project uses a different database.*

## 6. Flask Application Integration

- Import the `TxnLine` and `Tender` models into the Flask application.
- Ensure SQLAlchemy is initialized through the shared database extension.
- Register the relevant models with the application.
- Organize related API routes using Flask Blueprints.
- Use the application factory to initialize the Flask application and extensions.

## 7. Testing

| Test Case | Expected Result |
|---|---|
| Check `txn_line` table | Table exists in MySQL |
| Check `tender` table | Table exists in MySQL |
| Insert valid transaction line | Record inserted successfully |
| Insert valid tender record | Record inserted successfully |
| Insert a transaction line with an invalid transaction ID | Foreign key constraint rejects the record |
| Insert a tender with an invalid transaction ID | Foreign key constraint rejects the record |
| Insert a record without a mandatory field | NOT NULL constraint rejects the record |
| Insert a duplicate unique value | UNIQUE constraint rejects the record |

## 8. Tools and Technologies

- Python
- Flask
- Flask Blueprints
- Flask Application Factory
- Flask-SQLAlchemy
- SQLAlchemy ORM
- MySQL
- MySQL Workbench
- Visual Studio Code

## Expected Outcome

- MySQL table `txn_line` created successfully.
- MySQL table `tender` created successfully.
- Corresponding SQLAlchemy models implemented.
- Primary keys, foreign keys, and other specified constraints configured.
- Relationships with the `txn` table established.
- Models integrated into the Flask application.
- Database structures verified successfully.

## Deliverables

1. SQL script for creating the `txn_line` table.
2. SQL script for creating the `tender` table.
3. SQLAlchemy `TxnLine` model.
4. SQLAlchemy `Tender` model.
5. Database schema verification results.
6. Testing evidence.

## Conclusion

This task extends the RET-CP-02 POS database by introducing transaction line and tender tables. These tables organize purchased product details and payment information separately while maintaining relationships with the main transaction table. SQLAlchemy models provide ORM-based access to these records and support the application's future transaction processing features.

