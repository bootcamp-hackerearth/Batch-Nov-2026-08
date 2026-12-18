USE library_db;

-- Create authors table
CREATE TABLE IF NOT EXISTS authors (
author_id INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(100) NOT NULL UNIQUE,
country VARCHAR(60)
);

-- Add author_id to the existing books table
ALTER TABLE books
ADD COLUMN author_id INT NULL;

-- Copy existing author names into authors
INSERT IGNORE INTO authors (name)
SELECT DISTINCT author
FROM books
WHERE author IS NOT NULL;

-- Link existing books to their authors
UPDATE books b
INNER JOIN authors a
ON b.author = a.name
SET b.author_id = a.author_id;

-- Make author_id mandatory
ALTER TABLE books
MODIFY author_id INT NOT NULL;

-- Add foreign key relationship
ALTER TABLE books
ADD CONSTRAINT fk_books_authors
FOREIGN KEY (author_id)
REFERENCES authors(author_id)
ON UPDATE CASCADE
ON DELETE RESTRICT;

-- Remove the old author text column
ALTER TABLE books
DROP COLUMN author;

-- Verify the updated structure
DESCRIBE authors;
DESCRIBE books;

SELECT
b.book_id,
b.title,
a.name AS author_name
FROM books b
INNER JOIN authors a
ON b.author_id = a.author_id;