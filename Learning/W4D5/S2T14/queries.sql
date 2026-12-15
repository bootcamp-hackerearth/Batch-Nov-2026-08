-- 1. Display all books
SELECT * FROM books;

-- 2. Display all members
SELECT * FROM members;

-- 3. Display all loans
SELECT * FROM loans;

-- 4. Find books published after 1990
SELECT * FROM books WHERE published_year > 1990;

-- 5. Display books in ascending order of title
SELECT * FROM books ORDER BY title ASC;

-- 6. Find members whose names start with 'A'
SELECT * FROM members WHERE name LIKE 'A%';

-- 7. Count the total number of books
SELECT COUNT(*) AS total_books FROM books;

-- 8. Display loan details with book titles
SELECT loans.loan_id, books.title, loans.loan_date
FROM loans
JOIN books ON loans.book_id = books.book_id;

-- 9. Display loan details with member names
SELECT loans.loan_id, members.name, loans.loan_date
FROM loans
JOIN members ON loans.member_id = members.member_id;

-- 10. Find books that have not been returned
SELECT * FROM loans WHERE return_date IS NULL;