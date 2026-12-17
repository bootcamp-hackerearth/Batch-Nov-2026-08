
CREATE DATABASE IF NOT EXISTS pos_hands_on_db;
USE pos_hands_on_db;

-- Store transaction details
CREATE TABLE IF NOT EXISTS txn (
    txn_id INT PRIMARY KEY,
    store_id VARCHAR(20) NOT NULL,
    till_id VARCHAR(20) NOT NULL,
    txn_date DATE NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) NOT NULL
);

-- Products sold in the store
CREATE TABLE IF NOT EXISTS product (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL
);

-- Individual product lines in a transaction
CREATE TABLE IF NOT EXISTS txn_line (
    line_id INT PRIMARY KEY,
    txn_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    line_total DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (txn_id) REFERENCES txn(txn_id),
    FOREIGN KEY (product_id) REFERENCES product(product_id)
);

-- Payments made for transactions
CREATE TABLE IF NOT EXISTS tender (
    tender_id INT PRIMARY KEY,
    txn_id INT NOT NULL,
    payment_method VARCHAR(20) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (txn_id) REFERENCES txn(txn_id)
);




INSERT IGNORE INTO txn VALUES
(1, 'STORE01', 'TILL01', '2026-12-15', 1500.00, 'completed'),
(2, 'STORE01', 'TILL02', '2026-12-15', 800.00, 'completed'),
(3, 'STORE02', 'TILL01', '2026-12-16', 2500.00, 'completed'),
(4, 'STORE01', 'TILL01', '2026-12-16', 500.00, 'pending');

INSERT IGNORE INTO product VALUES
(1, 'Laptop', 50000.00),
(2, 'Mouse', 500.00),
(3, 'Keyboard', 1000.00),
(4, 'Monitor', 10000.00),
(5, 'USB Cable', 200.00);

INSERT IGNORE INTO txn_line VALUES
(1, 1, 2, 1, 500.00),
(2, 1, 3, 1, 1000.00),
(3, 2, 5, 4, 800.00),
(4, 3, 4, 2, 2000.00),
(5, 3, 2, 1, 500.00);

INSERT IGNORE INTO tender VALUES
(1, 1, 'UPI', 1500.00),
(2, 2, 'CASH', 800.00),
(3, 3, 'CARD', 2500.00);




SELECT
    txn.txn_id,
    txn.store_id,
    product.product_name,
    txn_line.quantity,
    txn_line.line_total
FROM txn
INNER JOIN txn_line
    ON txn.txn_id = txn_line.txn_id
INNER JOIN product
    ON txn_line.product_id = product.product_id;




SELECT
    txn.txn_id,
    txn.store_id,
    txn.till_id,
    product.product_name,
    txn_line.quantity,
    txn_line.line_total,
    tender.payment_method,
    tender.amount AS payment_amount,
    txn.txn_date
FROM txn
INNER JOIN txn_line
    ON txn.txn_id = txn_line.txn_id
INNER JOIN product
    ON txn_line.product_id = product.product_id
INNER JOIN tender
    ON txn.txn_id = tender.txn_id;




