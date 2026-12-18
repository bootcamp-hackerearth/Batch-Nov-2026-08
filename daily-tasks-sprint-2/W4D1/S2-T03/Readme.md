# W4D1 – S2-T03: Flask Basics & HTTP Essentials – RET-CP-02 Project Task

## Objective

Create a MySQL table named `txn` using the transaction data definition provided in the RET-CP-02 project data section. Implement the corresponding SQLAlchemy model with the required keys, constraints, and data types.

## 1. Database Setup

- Connect to the MySQL database used by the RET-CP-02 project.
- Select the project database.
- Review the transaction data section in the project specification.
- Identify the required columns, data types, primary key, foreign keys, and constraints.

## 2. Create MySQL Table – `txn`

Create the `txn` table based on the project data definition.

The table should include the following database elements as specified in the project requirements:

- Transaction identifier as the primary key.
- Required transaction attributes and appropriate data types.
- Foreign keys referencing related tables.
- NOT NULL constraints for mandatory fields.
- UNIQUE constraints for fields requiring unique values.
- DEFAULT constraints wherever specified.
- CHECK constraints for applicable business rules.

**Note:** Use the exact column names, data types, keys, and constraints from the RET-CP-02 data section. Do not assume or invent columns that are not included in the specification.

## 3. SQLAlchemy Model Implementation

Create a SQLAlchemy model named `Txn` corresponding to the MySQL `txn` table.

Example model structure:

```python
from extensions import db

class Txn(db.Model):
    __tablename__ = "txn"

    # Define columns based on the RET-CP-02 data section.
    # Example:
    # txn_id = db.Column(db.Integer, primary_key=True)
```

Configure the model with:
- Correct column names and data types.
- Primary key definitions.
- Foreign key references.
- Required and unique constraints.
- Default values and other specified constraints.

## 4. Database and Model Validation

Verify that the MySQL table and SQLAlchemy model have matching structures.

### MySQL Verification

```sql
DESCRIBE txn;
SHOW CREATE TABLE txn;
```

### SQLAlchemy Verification

- Confirm that the model uses `__tablename__ = "txn"`.
- Verify that all required columns are defined.
- Check primary key and foreign key configurations.
- Confirm that constraints match the project specification.

## 5. Flask Integration

- Import the `Txn` model into the Flask application.
- Ensure that SQLAlchemy is initialized correctly.
- Connect the application to the MySQL database.
- Verify that the application can access the `txn` table.

## 6. Testing

Perform the following checks:

| Test Case | Expected Result |
|---|---|
| Check whether `txn` table exists | Table is available in MySQL |
| Insert a valid transaction | Record is inserted successfully |
| Insert a record without a required field | Rejected according to the constraint |
| Insert a duplicate unique value | Rejected according to the constraint |
| Insert an invalid foreign key | Rejected according to the foreign key constraint |
| Retrieve transaction records | Records are returned successfully |

## 7. Tools and Technologies

- Python
- Flask
- Flask-SQLAlchemy
- SQLAlchemy ORM
- MySQL
- MySQL Workbench
- Visual Studio Code

## Expected Outcome

- MySQL table `txn` created successfully.
- Required primary keys and foreign keys configured.
- NOT NULL, UNIQUE, DEFAULT, and CHECK constraints applied as specified.
- SQLAlchemy model `Txn` implemented.
- Flask application connected to the transaction table.
- Database schema and ORM model validated.

## Deliverables

1. SQL script for creating the `txn` table.
2. SQLAlchemy `Txn` model.
3. Database schema verification output.
4. Testing results.

## Conclusion

This task establishes the transaction table for the RET-CP-02 POS application. Creating the MySQL table with the correct keys and constraints and implementing its corresponding SQLAlchemy model provides the database foundation for future transaction management and API development.