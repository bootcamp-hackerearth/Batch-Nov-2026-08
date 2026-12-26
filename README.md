# POS – Sprint 3: Frontend Development

## 1. Project Overview

**Project Name:** POS & In-Store Transaction Management System  
**Capstone ID:** RET-CP-08  
**Pod:** 8  
**Sprint:** Sprint 3 – Frontend Development  
**Branch:** `kiruthihashree-sprint-3`

Sprint 3 focuses on developing the frontend of the Point of Sale (POS) application using HTML5, CSS3, Bootstrap 5, and JavaScript.

The frontend will communicate with the Flask REST API developed in Sprint 2 to perform transactions, returns, void operations, synchronization, and reconciliation.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| HTML5 | Page structure and form validation |
| CSS3 | Styling and CSS variables |
| Bootstrap 5 | Responsive layouts, navigation, cards and tables |
| JavaScript | Form handling, validation, fetch API and dynamic updates |
| Fetch API | Communication with Flask REST endpoints |
| Flask | Backend REST API |
| MySQL | Database for transaction records |

## 3. Sprint 3 Objectives

- Develop the common POS application layout.
- Create transaction and return forms.
- Integrate frontend forms with Flask REST API endpoints.
- Implement transaction return and void actions.
- Build synchronization and reconciliation pages.
- Develop a dashboard to display important POS information.
- Implement JavaScript business-rule validation.
- Add search and filtering functionality.
- Make all pages responsive and accessible.

## 4. Functional Requirements

### A. Base Layout and Transaction Management

1. Create the common POS layout with:
   - Header
   - Navigation bar
   - Main content area
   - Footer
   - Bootstrap 5 and CSS variables

2. Build the transactions form page with HTML5 validation and submit data using `fetch()` to:

   `POST /api/v1/transactions`

3. Add a return action button with confirmation and status messages:

   `POST /api/v1/transactions/{txn_id}/returns`

4. Add a void action button with confirmation and status messages:

   `POST /api/v1/transactions/{txn_id}/void`

5. Review the transaction pages on mobile, tablet, and desktop screens.

### B. Returns, Synchronization and Dashboard

1. Build the no-receipt returns form with HTML5 validation:

   `POST /api/v1/returns/no-receipt`

2. Build the synchronization form with HTML5 validation:

   `POST /api/v1/sync`

3. Build the reconciliation list using a Bootstrap table and JavaScript:

   `GET /api/v1/reconciliation`

4. Create a dashboard using Bootstrap cards to display key counts and statuses from:
   - `txn`
   - `txn_line`
   - `tender`
   - `approval_log`

5. Add a search or filter input to the reconciliation list with a 300 ms debounce.

6. Implement JavaScript validation matching business rules R-01, R-02, R-03, and R-04.

### C. Responsive Design and Accessibility

- Use a mobile-first responsive layout.
- Use Bootstrap grid and breakpoints.
- Check mobile, tablet, and desktop layouts.
- Fix colour contrast issues.
- Provide keyboard navigation.
- Add visible focus indicators.
- Ensure forms have appropriate labels and validation messages.

## 5. Expected Frontend Pages

| Page | Main Functionality |
|---|---|
| Dashboard | Display transaction and system summary cards |
| Transactions | Create new POS transactions |
| Returns | Process no-receipt returns |
| Reconciliation | View and filter transaction reconciliation records |
| Sync | Submit offline transaction synchronization |
| Transaction Actions | Return or void an existing transaction |

## 6. Backend API Integration

The frontend communicates with the existing Flask backend through these REST API endpoints.

| HTTP Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/transactions` | Create a transaction |
| POST | `/api/v1/transactions/{txn_id}/returns` | Process a receipt-based return |
| POST | `/api/v1/transactions/{txn_id}/void` | Void a transaction |
| POST | `/api/v1/returns/no-receipt` | Process a no-receipt return |
| POST | `/api/v1/sync` | Synchronize offline transactions |
| GET | `/api/v1/reconciliation` | Retrieve reconciliation records |

**Note:** The frontend request bodies, required headers, and response handling must match the existing Flask API implementation.

## 7. JavaScript Functionality

JavaScript will be used for:

- Handling form submissions.
- Validating user input.
- Sending API requests using `fetch()`.
- Displaying success and error messages.
- Confirming return and void actions.
- Fetching reconciliation records.
- Filtering records using a debounced search input.
- Updating dashboard information.

## 8. Responsive Design

The application will support:

- Mobile phones
- Tablets
- Desktop screens

Bootstrap responsive classes and CSS media queries will be used to ensure the pages adapt to different screen sizes.

Accessibility checks will include keyboard navigation, visible focus indicators, meaningful labels, and sufficient colour contrast.

## 9. Testing

The frontend will be tested for:

- Valid and invalid form submissions.
- Successful API requests.
- API error responses.
- Return and void confirmation.
- Reconciliation data loading.
- Search and filtering.
- Dashboard data display.
- Mobile, tablet, and desktop layouts.
- Keyboard accessibility and colour contrast.

## 10. Expected Sprint 3 Outcome

At the end of Sprint 3, the POS application will have a responsive frontend connected to the Flask REST API.

Users will be able to create transactions, process returns, void transactions, synchronize offline transactions, view reconciliation records, and monitor important POS information through a dashboard.

---

**Repository:** https://github.com/bootcamp-hackerearth/Batch-Nov-2026-08.git

**Sprint 3 Branch:** `kiruthihashree-sprint-3`

**Sprint 3 Technologies:** HTML5 | CSS3 | Bootstrap 5 | JavaScript