# W7D3 – Responsive Design & Media Queries
## RET-CP-02 – POS & In-Store Transaction Management

### Task Details
- **Sprint:** 3
- **Week/Day:** W7D3
- **Task ID:** S3-T24
- **Topic:** Responsive Design & Media Queries
- **Module:** Reconciliation List Page

### Objective
Implemented the reconciliation list page in the RetailGrid POS Central frontend using Bootstrap, JavaScript Fetch API, and responsive CSS. The page retrieves reconciliation records from the Flask backend and displays them in a responsive Bootstrap table.

### Implementation Completed

1. Created the reconciliation list page inside the POS frontend.
2. Used a Bootstrap table to display reconciliation records in a structured format.
3. Integrated JavaScript `fetch()` to retrieve data from `GET /api/v1/reconciliation`.
4. Connected the frontend reconciliation page with the Flask backend API.
5. Dynamically displayed reconciliation records using JavaScript.
6. Applied responsive design to support desktop, tablet, and mobile screen sizes.
7. Used Bootstrap styling and CSS media queries to maintain a consistent layout.
8. Handled API responses and displayed appropriate messages when loading reconciliation data.

### Technologies Used
- HTML5
- CSS3
- Bootstrap 5
- JavaScript (Fetch API)
- Python Flask REST API
- MySQL

### API Integration

**Method:** GET

**Endpoint:**
```http
GET /api/v1/reconciliation
```

**Purpose:** Retrieves reconciliation records from the POS Central backend and displays them dynamically in the frontend Bootstrap table.

### Frontend Location

```text
pos/
└── frontend/
    ├── pages/
    │   └── reconciliation.html
    ├── css/
    │   └── reconciliation.css
    └── js/
        └── reconciliation.js
```



### Outcome
Successfully implemented the responsive reconciliation list page and integrated it with the POS Central Flask backend using JavaScript Fetch API. Reconciliation records are retrieved from the backend and displayed dynamically in a Bootstrap table across different screen sizes.