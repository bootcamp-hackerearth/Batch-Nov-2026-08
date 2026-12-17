use pos_db;

select count(*) as total_transactions from txn;

select author, sum(grand_total) as total_amount from txn group by status

select author, sum(grand_total) as total_amount from txn group by status having sum(grand_total)>10000;
 


select txn_id, cashier_id , status, CASE WHEN status='completed' THEN 'completed'
                WHEN tax_total>subtotal THEN 'tax error'
                ELSE 'all good'
            END AS amount_state from txn;


            