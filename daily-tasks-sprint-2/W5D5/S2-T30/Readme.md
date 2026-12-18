# W5D5 – S2-T30: Flask-Migrate & Sprint 2 Project Completion – RET-CP-02 Project Task

## Objective

Complete the RET-CP-02 POS and in-store transaction management project by implementing database migrations using Flask-Migrate, securing application configuration with environment variables, exporting the Postman collection, and documenting the REST API endpoints.

## 1. Implement Flask-Migrate for All Tables

- Install and configure Flask-Migrate in the Flask application.
- Connect Flask-Migrate with the SQLAlchemy database instance.
- Ensure all SQLAlchemy models are imported and registered.
- Initialize the migrations directory.
- Generate migration scripts for all project tables.
- Review migration scripts before applying them.
- Apply migrations using `flask db upgrade`.
- Verify that all tables and relationships are created correctly.
- Check primary keys, foreign keys, unique constraints, and other database constraints.

### Important Commands

```bash
pip install Flask-Migrate

flask --app app db init

flask --app app db migrate -m "Initial database migration"

flask --app app db upgrade

flask --app app db current

flask --app app db history
```

**Note:** Run `flask db init` only once. If the database already contains tables, inspect its schema and migration history before generating or applying migrations. Avoid recreating existing tables or losing stored data.

## 2. Move Database URL and Secret Key to .env

Store sensitive application configuration in a `.env` file instead of hardcoding credentials in Python files.

### Install Required Package

```bash
pip install python-dotenv
```

### Create `.env` File

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/library_db
SECRET_KEY=your-secure-secret-key
```

Replace the database username, password, and database name with the actual project configuration.

### Configure Flask Application

```python
import os
from dotenv import load_dotenv

load_dotenv()

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
```

### Update .gitignore

Add the following entries:

```gitignore
.env
__pycache__/
*.pyc
.venv/
venv/
```

- Never commit `.env` to GitHub.
- Keep a `.env.example` file containing placeholder values for other developers.
- Use a strong secret key and protect database credentials.

## 3. Export the Postman Collection

Export the Postman collection containing the RET-CP-02 API endpoints.

### Steps

1. Open Postman.
2. Select the RET-CP-02 project collection.
3. Verify that all API requests are included.
4. Check HTTP methods, request URLs, headers, and JSON request bodies.
5. Include successful and failure test scenarios.
6. Export the collection in Collection v2.1 JSON format.
7. Save the exported file inside the project folder.

### Suggested Collection Contents

- Store and till management APIs.
- Product and inventory APIs.
- Transaction creation APIs.
- Payment and tender APIs.
- Return and void APIs.
- Offline transaction APIs.
- Reconciliation APIs.

### Expected File

`RET-CP-02_Postman_Collection.json`

## 4. Write API README Documentation

Create an API README that explains how to install, configure, run, and test the Flask application.

The documentation should include:

- Project overview.
- Features and implemented modules.
- Technology stack.
- Installation instructions.
- Environment variable configuration.
- Database setup and migration commands.
- Application startup instructions.
- API endpoint documentation.
- Request and response examples.
- HTTP status codes and error handling.
- Postman collection import and testing instructions.

## 5. Suggested Project Structure

```text
RET-CP-02/
│
├── app.py
├── extensions.py
├── models.py
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
│
├── migrations/
│   ├── versions/
│   └── ...
│
├── routes/
│   ├── stores.py
│   ├── transactions.py
│   ├── payments.py
│   └── reconciliation.py
│
├── tests/
│   └── ...
│
├── postman/
│   └── RET-CP-02_Postman_Collection.json
│
└── README.md
```

*The structure is a suggested organization. Retain the existing project structure if the application already uses a different layout.*

## 6. Validation and Testing

- Verify that Flask-Migrate detects all registered SQLAlchemy models.
- Apply migrations and confirm that the database schema is updated.
- Verify that the application reads database credentials and the secret key from `.env`.
- Confirm that `.env` is excluded from Git tracking.
- Import the exported Postman collection into Postman.
- Execute the documented API requests.
- Verify successful responses and expected error responses.
- Confirm that the API README contains accurate setup and usage instructions.

## 7. Tools and Technologies

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Alembic
- MySQL
- PyMySQL
- python-dotenv
- Postman
- Git and GitHub
- Visual Studio Code

## Expected Outcome

- Flask-Migrate configured for all project tables.
- Database migration scripts generated and applied successfully.
- Database URL and secret key moved to environment variables.
- Sensitive configuration excluded from version control.
- Postman collection exported in JSON format.
- API documentation created with setup and endpoint instructions.
- RET-CP-02 project organized and documented for completion.

## Deliverables

1. Flask-Migrate configuration and migration scripts.
2. `.env.example` and updated `.gitignore`.
3. Updated application configuration.
4. `RET-CP-02_Postman_Collection.json`.
5. Complete API `README.md`.
6. Test execution results and validation evidence.

## Conclusion

This task completes the project configuration and documentation activities for RET-CP-02. Flask-Migrate provides controlled database schema management, environment variables protect sensitive configuration, Postman supports API testing, and the API README helps developers understand and run the application.