# RetailGrid POS Central – Sprint 3 Frontend

## About

This branch contains the common frontend structure and UI setup for our POS Central project.

All team members should follow the same layout, styling, and navigation to maintain a consistent UI.

## Project Folder Structure

```text
pos/
└── frontend/
    ├── index.html
    ├── pages/
    │   ├── login.html
    │   ├── dashboard.html
    │   ├── transactions.html
    │   ├── returns.html
    │   ├── no_receipt_returns.html
    │   ├── sync.html
    │   └── reconciliation.html
    │
    ├── css/
    │   ├── common.css
    │   ├── dashboard.css
    │   ├── transactions.css
    │   ├── returns.css
    │   ├── no_receipt_returns.css
    │   ├── sync.css
    │   └── reconciliation.css
    │
    ├── js/
    │   ├── app.js
    │   ├── dashboard.js
    │   ├── transactions.js
    │   ├── returns.js
    │   ├── no_receipt_returns.js
    │   ├── sync.js
    │   └── reconciliation.js
    │
    └── vendor/
        └── bootstrap/
            ├── bootstrap.min.css
            └── bootstrap.bundle.min.js
```

## Common Files

- `index.html` – Main application layout with header, sidebar, and footer.
- `pages/login.html` – Login page for demo employee access.
- `pages/dashboard.html` – Dashboard page displaying POS summary and quick actions.
- `css/common.css` – Shared styles for all pages.
- `css/dashboard.css` – Dashboard-specific styles.
- `js/app.js` – Handles navigation, authentication flow, and page loading.
- `js/dashboard.js` – Handles dashboard data and functionality.
- `vendor/bootstrap/` – Bootstrap CSS and JavaScript files.

## Page Development

Each member can work on their assigned page using separate HTML, CSS, and JS files.

- Dashboard
- Transactions
- Returns
- No-Receipt Returns
- Synchronization
- Reconciliation

Page HTML files should contain only their page content. Do not duplicate the common header, sidebar, or footer.

## Team Guidelines

1. Do not modify the common layout without discussing it with the team.
2. Reuse `common.css` for shared styling.
3. Keep page-specific styles in separate CSS files.
4. Keep page-specific JavaScript in separate JS files.
5. Maintain the same RetailGrid theme across all pages.
6. Test your page before pushing changes.

## Demo Login

- **Username:** `demo`
- **Password:** `demo123`

*Note: This is only a frontend demo login, not real authentication.*

## Run the Frontend

Open `pos/frontend/index.html` using VS Code Live Server.

Keep the UI consistent and follow the shared structure while developing your assigned module.