
-- W4D4 - S2-T11
-- SQL DDL: Databases, Tables and Constraints

-- 1. Create database
CREATE DATABASE IF NOT EXISTS library_db;

-- Select database
USE library_db;

-- 2. Create books table
CREATE TABLE IF NOT EXISTS books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    published_year INT,
    CHECK (published_year IS NULL OR
           published_year BETWEEN 1450 AND 2100)
);

-- 3. Create members table
CREATE TABLE IF NOT EXISTS members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    member_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(15)
);

-- 4. Create loans table
CREATE TABLE IF NOT EXISTS loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    return_date DATE,

    CONSTRAINT fk_loans_books
        FOREIGN KEY (book_id)
        REFERENCES books(book_id),

    CONSTRAINT fk_loans_members
        FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    CONSTRAINT chk_return_date
        CHECK (return_date IS NULL OR return_date >= loan_date)
);

-- 5. Insert valid book records
INSERT INTO books (title, author, isbn, published_year)
VALUES
('The Guide', 'R.K. Narayan', '9780143039648', 1958),
('Animal Farm', 'George Orwell', '9780451526342', 1945);

-- 6. Insert valid member records
INSERT INTO members (member_name, email, phone)
VALUES
('Arun Kumar', 'arun@example.com', '9876543210'),
('Priya', 'priya@example.com', '9876543211');

-- 7. Insert valid loan records
INSERT INTO loans (book_id, member_id, loan_date, return_date)
VALUES
(1, 1, '2026-12-01', '2026-12-10'),
(2, 2, '2026-12-05', NULL);

-- 8. Display table structures
DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;

-- 9. Display inserted records
SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;
