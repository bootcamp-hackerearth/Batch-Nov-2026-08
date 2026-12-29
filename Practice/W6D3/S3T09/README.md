## S3-T09 – Return with Receipt

**Objective:** Implement the receipt-based return functionality in the POS frontend by integrating with the Flask REST API.

### Implementation Details

- Created a Returns form in `pos/frontend/templates/index.html`.
- Added inputs for:
  - Transaction ID
  - Transaction line number
  - Return quantity
  - Refund tender (Cash, Card, UPI, Gift Card)
- Created separate JavaScript file: `pos/frontend/js/returns.js`.
- Integrated the frontend with the backend using the Fetch API.
- Added a confirmation popup using `window.confirm()`.
- Implemented success and error status messages.
- Connected to the existing Flask API.

### API Integration

**Endpoint:**
`POST /api/v1/transactions/{txn_id}/returns`

**Request Body:**
```json
{
  "lines": [
    {
      "line_no": 1,
      "qty": 1
    }
  ],
  "refund_tender": "cash"
}
```

**Successful Response:** HTTP `201 Created`

### Testing Results

| Test | Result |
|---|---|
| Returns form display | Passed |
| Input validation | Passed |
| Confirmation popup | Passed |
| API POST request | Passed |
| Successful return | Passed |
| Refund amount display | Passed |
| Error handling implementation | Passed |

### Successful Test Output

- Return ID: `cce628a8-b6f4-48b4-a57c-4f8a5170eaf1`
- Refund Amount: ₹60.00
- HTTP Status: `201 Created`

**Status:** Implementation and successful API integration test completed.