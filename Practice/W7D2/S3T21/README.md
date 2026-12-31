# S3-T21 – Offline Transaction Sync

## Objective
Build an Offline Transaction Sync page for the RetailGrid POS application to synchronize offline transactions with the central system.

## Implementation
1. Created `sync.html` with an Offline Transaction Sync form.
2. Added HTML5 validation using the `required` attribute.
3. Created `sync.js` to validate the entered JSON data.
4. Checked that the JSON contains a `transactions` array.
5. Added maximum batch-size validation of 500 transactions.
6. Used JavaScript `fetch()` to send a POST request to `/api/v1/sync`.
7. Displayed the synchronization status and API response on the page.
8. Added the Offline Sync link to the dashboard sidebar, dashboard card, and Quick Actions.
9. Added the `/sync` frontend route in `app.py`.
10. Reused the existing `common.css` styles for a consistent RetailGrid design.

## API Endpoint
**POST** `/api/v1/sync`

## Testing
- Opened the Offline Sync page successfully.
- Tested JSON validation.
- Tested the transactions array requirement.
- Tested the maximum batch-size validation.
- Successfully synchronized one offline transaction.

## Successful Test Result
```json
{
    "accepted": 1,
    "duplicates": [],
    "message": "Sync completed",
    "rejected": []
}
```

## Files Updated
- `pos/api/app.py`
- `pos/frontend/templates/index.html`
- `pos/frontend/templates/sync.html`
- `pos/frontend/js/sync.js`
- `pos/frontend/css/common.css`

## Conclusion
Successfully implemented and tested the Offline Transaction Sync page. The application can submit offline transaction data to the backend API and display the synchronization results.