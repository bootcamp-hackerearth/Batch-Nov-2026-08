insert into txn_line (txn_id, line_no, sku_id , qty , unit_price, line_discount_pct, tax_rate, line_total) values("T-101",1,"SKU-203",2,18.99,0.18,32.25);

select * from txn_line


select * from txn_line order by txn_id;
select count(*) from txn_line group by txn_id;



start transaction;
insert into txn_line (txn_id, line_no, sku_id , qty , unit_price, line_discount_pct, tax_rate, line_total) values("T-101",1,"SKU-203",2,18.99,0.18,32.25);
commit;
