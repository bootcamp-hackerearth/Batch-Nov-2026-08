USE library_db;

-- QUERY 1: INNER JOIN


SELECT
    l.loan_id,
    m.name AS member_name,
    b.title AS book_title,
    l.loan_date,
    l.due_date,
    l.return_date,
    l.status
FROM loans l
INNER JOIN members m
    ON l.member_id = m.member_id
INNER JOIN books b
    ON l.book_id = b.book_id;

-- QUERY 2: LEFT JOIN with IS NULL

SELECT
    m.member_id,
    m.name,
    m.email
FROM members m
LEFT JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_id IS NULL;


-- QUERY 3: SELF JOIN

SELECT
    b1.title AS book_one,
    b2.title AS book_two,
    b1.author
FROM books b1
INNER JOIN books b2
    ON b1.author = b2.author
WHERE b1.book_id < b2.book_id;


-- QUERY 4: FOUR-TABLE JOIN

SELECT
    l.loan_id,
    m.name AS member_name,
    b.title AS book_title,
    a.author_name,
    b.price,
    l.loan_date,
    l.due_date,
    l.return_date,
    l.status
FROM loans l
INNER JOIN members m
    ON l.member_id = m.member_id
INNER JOIN books b
    ON l.book_id = b.book_id
INNER JOIN authors a
    ON b.author = a.author_name;


