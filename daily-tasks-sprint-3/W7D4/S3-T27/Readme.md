# W7D4 – Bootstrap 5: Setup, Grid & Utilities
## RET-CP-02 – POS & In-Store Transaction Management

### Task Details
- **Sprint:** 3
- **Week/Day:** W7D4
- **Task ID:** S3-T27
- **Topic:** Bootstrap 5: Setup, Grid & Utilities
- **Module:** POS Central Dashboard

### Objective
Implemented a responsive POS Central dashboard using Bootstrap 5 cards and grid utilities to display important transaction information and status from the backend database tables.

### Implementation Completed

1. Integrated Bootstrap 5 into the POS frontend using the existing Bootstrap setup.
2. Designed a responsive dashboard layout using Bootstrap container, row and column classes.
3. Created Bootstrap cards to display key transaction statistics.
4. Integrated dashboard information from the `txn` table to display transaction counts and statuses.
5. Used the `txn_line` table to represent transaction line information.
6. Used the `tender` table to display payment-related counts and information.
7. Used the `approval_log` table to display approval-related counts and information.
8. Applied Bootstrap spacing, display, and responsive utility classes to maintain a consistent dashboard layout.
9. Ensured dashboard cards adapt to mobile, tablet, and desktop screen sizes.

### Dashboard Information

| Database Table | Dashboard Information |
|---|---|
| `txn` | Total transactions and transaction status |
| `txn_line` | Total transaction lines |
| `tender` | Total tenders and payment information |
| `approval_log` | Total approval records |

### Technologies Used
- HTML5
- CSS3
- Bootstrap 5
- JavaScript
- Python Flask REST API
- MySQL

### Project Location

```text
pos/
└── frontend/
    ├── index.html
    ├── pages/
    ├── css/
    ├── js/
    └── vendor/
        └── bootstrap/
```

### Outcome
Successfully implemented the POS Central dashboard with Bootstrap 5 cards to present key counts and status information from the transaction, transaction line, tender, and approval log database tables. Applied Bootstrap grid and utility classes to create a consistent and responsive dashboard as part of the RET-CP-02 POS application.