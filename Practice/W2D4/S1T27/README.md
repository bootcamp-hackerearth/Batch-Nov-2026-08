# S1-T27 – Discounts and Returns

## F-02: Discounts
- Validated cashier line discounts.
- Allowed discounts up to 10%.
- Rejected discounts above 10%.
- Calculated discount amount in paise.

## F-03: Returns with Receipt
- Added return validation.
- Checked original transaction ID.
- Checked line number and return quantity.
- Calculated refund amount.

## Testing
- Tested valid 5% and 10% discounts.
- Tested rejection of a 15% discount.
- Tested a valid return.
- Tested rejection when return quantity exceeds purchased quantity.

## Pending
- 30-day receipt validation.
- Checking previously returned quantities.
- Full integration testing.
