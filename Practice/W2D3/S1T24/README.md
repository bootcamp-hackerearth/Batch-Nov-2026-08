# S1-T24 – Sync Deduplication (F-07)

## Objective
To implement a simple transaction deduplication function for the POS application.

## File Created
`pos/sync/deduplication.py`

## Concepts Used
- Python functions
- Lists
- Sets
- Dictionaries
- For loop
- If-else conditions
- Try-except
- Basic exception handling

## Implementation
The `deduplicate()` function separates transactions into three categories:

1. **Accepted:** Valid transactions with correct grand totals.
2. **Duplicates:** Transactions whose IDs already exist.
3. **Rejected:** Transactions with missing IDs, invalid totals, or validation errors.

The function also checks that a sync batch does not contain more than 500 transactions.

## Manual Testing
|         Test case       | Expected result |
 
| Valid transaction       |     Accepted    |    
| Existing transaction ID |     Duplicate   |
| Incorrect grand total   |     Rejected    |

## Result
Implemented and manually checked the basic F-07 sync deduplication functionality successfully.