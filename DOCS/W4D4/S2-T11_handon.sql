create database if not exists pos_db;
use pos_db;


create table if not exists txn (
    txn_id int primary key AUTO_INCREMENT,
    store_id int not null,
    total_amt decimal(10,2) not null,
    created_at timestamp default current_timestamp,
    
    index idx_store_id (store_id)
);


create table if not exists txn_line (
    txn_line_id int primary key AUTO_INCREMENT,
    txn_id int not null,
    sku varchar(50) not null,
    qty int not null,
    price decimal(10,2) not null,
    
    index idx_txn_id (txn_id),
    foreign key (txn_id) references txn(txn_id)
    on delete cascade
);