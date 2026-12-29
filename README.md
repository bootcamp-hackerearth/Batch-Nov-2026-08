# RetailGrid POS Central – Sprint 3 Frontend

## About

This branch contains the common frontend structure and UI setup for the POS Central project.

It establishes a shared layout, styling, navigation, and design system to maintain a consistent user interface across all project modules.

The frontend is developed using HTML, CSS, JavaScript, and Bootstrap 5, following a modular structure for easier development and integration.

## Project Folder Structure

```text
pos/
└── frontend/
    ├── index.html
    │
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

- `index.html` – Main application layout with the common header, sidebar, content area, and footer.
- `pages/login.html` – Login page providing demo employee access.
- `pages/dashboard.html` – Dashboard displaying POS summary information and quick actions.
- `css/common.css` – Shared styles for common layout components and UI elements.
- `css/dashboard.css` – Dashboard-specific styling.
- `js/app.js` – Handles common navigation, demo login flow, and page loading.
- `js/dashboard.js` – Handles dashboard data and functionality.
- `vendor/bootstrap/` – Locally stored Bootstrap 5 CSS and JavaScript files.

Each module also has its own HTML, CSS, and JavaScript files to maintain separation of responsibilities.

## UI Wireframes and Reference Screenshots

UI wireframes and browser screenshots of the implemented HTML pages are included as frontend design references.

- **UI Wireframes:** Illustrate the planned page structure, layout, navigation, and component placement.
- **HTML Output Screenshots:** Show the actual browser-rendered implementation of the frontend pages.

These references document the frontend design and demonstrate consistency across the RetailGrid POS Central application.

## Page Development

The frontend consists of the following modules:

- Dashboard
- Transactions
- Returns
- No-Receipt Returns
- Synchronization
- Reconciliation

Each module follows a modular implementation approach:

- Individual HTML files contain only their respective page content.
- Shared header, sidebar, and footer components are maintained in the common application layout.
- Shared styling is maintained in `common.css`.
- Module-specific styling is maintained in separate CSS files.
- Module functionality is maintained in separate JavaScript files.

## Frontend Design Standards

The RetailGrid POS Central frontend follows a common design system to provide a uniform user experience across all modules.

- A consistent color palette, typography, and visual identity.
- A shared application layout consisting of a header, sidebar, main content area, and footer.
- Reusable UI components, including buttons, cards, tables, forms, and navigation elements.
- Bootstrap 5 integration for responsive layouts and UI components.
- Centralized styling of common elements through `common.css`.
- Modular CSS and JavaScript files for individual page requirements.
- Responsive layouts supporting desktop, tablet, and mobile devices.
- Consistent spacing, alignment, and component placement throughout the application.

## Development Approach

The frontend follows a modular and reusable development approach.

- A common application layout is shared across all modules to maintain structural consistency.
- Shared styles and UI components are organized in `common.css`.
- Individual modules have dedicated HTML, CSS, and JavaScript files.
- The provided UI wireframes and browser screenshots document the intended design and current implementation.
- Common navigation and layout components are integrated through the main application structure.
- Frontend pages are designed to work with the existing POS Central Flask backend APIs.
- Page functionality, navigation, and responsive behavior are considered as part of frontend implementation and integration.
## Demo Login

| Field | Value |
|---|---|
| Username | `demo` |
| Password | `demo123` |

*Note: The login functionality is a frontend-only demo implementation. It does not provide production-level authentication or backend security.*

## Run the Frontend

The frontend can be launched using the VS Code Live Server extension.

1. Open the project in VS Code.
2. Navigate to `pos/frontend/index.html`.
3. Right-click the file.
4. Select **Open with Live Server**.
5. The RetailGrid POS Central frontend will open in the browser.

The frontend uses a modular page structure and shared design components to support consistent development, testing, and integration across all POS Central modules.