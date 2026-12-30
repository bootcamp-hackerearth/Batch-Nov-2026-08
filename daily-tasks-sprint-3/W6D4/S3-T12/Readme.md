# W6D4 – CSS3 Core: Selectors & the Box Model – RET-CP-02 Project Task

**Sprint:** 3  
**Week:** 6  
**Day:** 4  
**Task ID:** S3-T12  
**Project:** RET-CP-02 – POS & In-Store Transaction Management  
**Topic:** CSS3 Core: Selectors & the Box Model

## Objective

To apply CSS3 selectors and box model concepts while implementing transaction void functionality in the POS Central frontend.

## Implementation Completed

- Added action buttons to the Transactions page to void existing transactions.
- Integrated the void action with the backend API using the `POST /api/v1/transactions/{txn_id}/void` endpoint.
- Implemented a confirmation step before processing a transaction void request.
- Used JavaScript Fetch API to send void requests to the backend.
- Displayed appropriate success or error status messages after the API response.
- Applied CSS selectors to style transaction action buttons and related UI elements.
- Used box model properties such as margin, padding, border, and width to maintain proper spacing and alignment.
- Maintained consistent styling with the existing POS Central frontend design.

## Technologies Used

- HTML5 – Transaction action buttons and confirmation interface.
- CSS3 – Selectors and box model styling.
- JavaScript – Confirmation handling and API integration using Fetch API.
- Bootstrap 5 – UI components and responsive styling.
- Flask REST API – Backend transaction void integration.

## Key Concepts Applied

- CSS element, class, and ID selectors.
- CSS box model.
- Margin, padding, border, and content.
- Button styling and hover effects.
- JavaScript event handling.
- Fetch API POST requests.
- API response handling and status messages.

## Expected Outcome

Successfully implemented transaction void action buttons with confirmation and status messages, integrated with the existing backend API.

## Conclusion

Completed the RET-CP-02 project task by adding transaction void functionality to the POS Central frontend. Applied CSS selectors and box model concepts to maintain consistent button styling, spacing, and layout while integrating the frontend with the backend API.

**Task Status: Completed**