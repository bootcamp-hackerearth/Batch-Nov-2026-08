# S3-T06 – HTML Forms & Tables: POS Transaction Form

## Objective
To implement an HTML5 transaction form in the existing POS (Point of Sale) application and integrate it with the Flask transaction API.

## Implementation

1. Created a New Sale Transaction form in `pos/templates/index.html`.
2. Added cashier ID, product selection, quantity, unit price, GST rate, payment method and payment reference fields.
3. Used HTML5 validation attributes such as `required`, `min`, `max`, `step`, `pattern` and appropriate input types.
4. Added JavaScript to calculate the transaction total.
5. Used JavaScript `fetch()` to submit transaction data to the backend.
6. Integrated the form with `POST /api/v1/transactions`.
7. Generated a unique Idempotency-Key for each transaction request.
8. Displayed the transaction ID and total amount after successful submission.

## API Integration

**Endpoint:** `POST /api/v1/transactions`

**Request format:** JSON

The request includes:
- Cashier ID
- Product SKU
- Quantity
- Unit price
- GST rate
- Payment method
- Payment reference when required

**Successful response:** HTTP 201 Created.


## Conclusion

Successfully implemented and tested the HTML5 POS transaction form. The frontend communicates with the existing Flask backend using the Fetch API, and transaction creation works correctly. All 91 existing automated tests passed.