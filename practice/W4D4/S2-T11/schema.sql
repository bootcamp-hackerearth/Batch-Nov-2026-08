-- Create library database
CREATE DATABASE library_db;

-- Select database
USE library_db;

-- ==========================================
-- 2. CREATE BOOKS TABLE
-- ==========================================

CREATE TABLE books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    price DECIMAL(8,2) NOT NULL,

    CONSTRAINT chk_book_price CHECK (price >= 0)
);

-- ==========================================
-- 3. CREATE MEMBERS TABLE
-- ==========================================

CREATE TABLE members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(15) UNIQUE,

    CONSTRAINT chk_member_name CHECK (CHAR_LENGTH(TRIM(name)) > 0)
);

-- ==========================================
-- 4. CREATE LOANS TABLE
-- ==========================================

CREATE TABLE loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'Borrowed',

    -- Foreign key to books table
    CONSTRAINT fk_loan_book
        FOREIGN KEY (book_id)
        REFERENCES books(book_id),

    -- Foreign key to members table
    CONSTRAINT fk_loan_member
        FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    -- CHECK constraints
    CONSTRAINT chk_due_date
        CHECK (due_date >= loan_date),

    CONSTRAINT chk_return_date
        CHECK (return_date IS NULL OR return_date >= loan_date),

    CONSTRAINT chk_loan_status
        CHECK (status IN ('Borrowed', 'Returned', 'Overdue'))
);



-- ==========================================
-- 5. INSERT VALID BOOK RECORDS
-- ==========================================

INSERT INTO books (isbn, title, author, price)
VALUES
('9780132350884', 'Clean Code', 'Robert C. Martin', 550.00),
('9780201633610', 'Design Patterns', 'Erich Gamma', 650.00),
('9780131103627', 'The C Programming Language', 'Brian Kernighan', 450.00);


INSERT INTO members (name, email, phone)
VALUES
('Priya', 'priya@gmail.com', '9876543210'),
('Arun', 'arun@gmail.com', '9876543211'),
('Divya', 'divya@gmail.com', '9876543212');


INSERT INTO loans
(book_id, member_id, loan_date, due_date, return_date, status)
VALUES
(1, 1, '2026-12-01', '2026-12-15', NULL, 'Borrowed'),
(2, 2, '2026-12-02', '2026-12-16', '2026-12-10', 'Returned'),
(3, 3, '2026-12-03', '2026-12-17', NULL, 'Overdue');

-- ==========================================
-- 8. VIEW TABLE DATA
-- ==========================================

SELECT * FROM books;

SELECT * FROM members;

SELECT * FROM loans;

INSERT INTO books (isbn, title, author, price)
VALUES ('9780132350884', 'Another Book', 'Test Author', 300);
INSERT INTO books (isbn, title, author, price)
VALUES ('1111111111111', 'Invalid Book', 'Test Author', -100);
INSERT INTO members (name, email, phone)
VALUES ('Another Priya', 'priya@gmail.com', '9000000000');

INSERT INTO loans
(book_id, member_id, loan_date, due_date, status)
VALUES (999, 1, '2026-12-01', '2026-12-15', 'Borrowed');