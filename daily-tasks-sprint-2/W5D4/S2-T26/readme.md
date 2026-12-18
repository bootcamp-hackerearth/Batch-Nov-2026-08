# W5D4 – S2-T26: SQLAlchemy ORM Models & CRUD in Flask – Guided Hands-on Task

## Objective
Implement SQLAlchemy ORM models and CRUD operations in a Flask application connected to a MySQL database. Replace in-memory data storage with database persistence and establish relationships between Authors and Books.

## Tasks Completed

### 1. Install Required Packages
Installed the required Python packages:
- Flask
- Flask-SQLAlchemy
- PyMySQL

### 2. Configure Database Connection
- Configured Flask-SQLAlchemy in the Flask application.
- Connected the application to the MySQL database.
- Initialized the SQLAlchemy database extension.

### 3. Create ORM Models
Created the following SQLAlchemy models:

**Author Model**
- Defined author ID, name, and country fields.
- Configured the primary key and unique author name.
- Established a one-to-many relationship with Books.

**Book Model**
- Defined book ID, title, ISBN, published year, and author ID.
- Configured the author ID as a foreign key.
- Established a relationship with the Author model.

**Member Model**
- Defined member ID, member name, email, and phone fields.
- Configured primary key and unique email constraints.

### 4. Implement CRUD Operations
Implemented REST API endpoints for:

- **Create:** Add new authors, books, and members.
- **Read:** Retrieve all records and individual records by ID.
- **Update:** Modify existing author, book, and member details.
- **Delete:** Remove records while handling related-record constraints.

### 5. Handle Database Operations
- Used `db.session.add()` to insert records.
- Used `db.session.commit()` to save changes.
- Used `db.session.get()` to retrieve records by primary key.
- Used `db.session.delete()` to delete records.
- Used `db.session.rollback()` to handle database errors.

### 6. Test APIs Using Postman
- Tested API endpoints using Postman.
- Verified successful author creation and retrieval.
- Checked the Author–Book relationship through the API response.
- Tested CRUD operations for authors, books, and members.

## Tools and Technologies
- Python
- Flask
- Flask-SQLAlchemy
- SQLAlchemy ORM
- PyMySQL
- MySQL
- Postman
- Visual Studio Code

## Expected Outcome
- Flask application connected successfully to MySQL using SQLAlchemy.
- ORM models created for Authors, Books, and Members.
- One-to-many relationship established between Authors and Books.
- CRUD operations implemented using SQLAlchemy sessions.
- API endpoints tested using Postman.
- Data stored persistently in the MySQL database instead of in-memory storage.

## Deliverables
- `app.py` – Flask application and CRUD API routes.
- `extensions.py` – SQLAlchemy database initialization.
- `models.py` – Author, Book, and Member ORM models.
- `requirements.txt` – Required Python packages.
- `migrate.sql` – Database schema migration script, where required.
- Postman API testing results.