use library_db;

-- one extra loan so book 1 is borrowed more than the average
insert ignore into loans values (4, 2, 1, '2026-12-12', 'on time');

-- 1. books borrowed more than the average times (scalar subquery)
select books.title, count(loans.loan_id) as times_borrowed
from books
join loans on books.book_id = loans.book_id
group by books.book_id, books.title
having count(loans.loan_id) > (
    select avg(cnt) from (
        select count(*) as cnt from loans group by book_id
    ) as book_counts
);

-- 2. members who have a loan that is not returned
select members.name
from members
where exists (
    select 1 from loans
    where loans.member_id = members.member_id
      and loans.status <> 'returned'
);

-- 3. each member's latest loan (correlated subquery)
select members.name, loans.loan_id, loans.loan_date
from members
join loans on loans.member_id = members.member_id
where loans.loan_date = (
    select max(l2.loan_date)
    from loans l2
    where l2.member_id = members.member_id
);

-- 4. same two reports rewritten with WITH
with loan_counts as (
    select book_id, count(*) as times_borrowed
    from loans
    group by book_id
)
select books.title, loan_counts.times_borrowed
from books
join loan_counts on books.book_id = loan_counts.book_id
where loan_counts.times_borrowed > (select avg(times_borrowed) from loan_counts);

with active_loans as (
    select distinct member_id from loans where status <> 'returned'
)
select members.name
from members
where members.member_id in (select member_id from active_loans);
