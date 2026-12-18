# W5D2 – SQL JOINs
## S2-T21 – RET-CP-02 Project Task

## 1. Objective

Implement the end-of-day reconciliation API for the RET-CP-02 POS and in-store transaction management system using SQL JOIN concepts.

The API retrieves reconciliation details for a particular store, till and business date.

## 2. API Details

**Endpoint:**

```http
GET /api/v1/reconciliation?store_id=&till_id=&date=
```

**Purpose:** Generate an end-of-day reconciliation report using the selected store, till and date.

**Query Parameters:**

| Parameter | Description |
|---|---|
| `store_id` | Unique ID of the store |
| `till_id` | Unique ID of the till |
| `date` | Business date for reconciliation |

## 3. Functional Requirements

- Accept `store_id`, `till_id` and `date` as query parameters.
- Validate the requested store and till.
- Retrieve the relevant transaction and reconciliation information.
- Use SQL JOINs to combine related records from multiple database tables.
- Generate the end-of-day reconciliation response.
- Return appropriate error responses for invalid store or till references.

## 4. Error Handling

According to TDD Section 14:

| HTTP Status | Error Condition |
|---|---|
| 404 Not Found | Unknown store |
| 404 Not Found | Unknown till |

The API should return a meaningful error message when the requested store or till does not exist.

## 5. SQL JOIN Concepts Used

- **INNER JOIN:** Retrieve matching records from related tables.
- **LEFT JOIN:** Include records from one table even when matching records are unavailable in another table.
- **Multiple JOINs:** Combine store, till and transaction information.
- **WHERE:** Filter records using store ID, till ID and business date.
- **Aggregate Functions:** Calculate reconciliation totals when required.

## 6. Expected API Behaviour

1. Receive the reconciliation request.
2. Read the store ID, till ID and business date.
3. Check whether the requested store exists.
4. Check whether the requested till exists.
5. Retrieve the relevant records using SQL JOINs.
6. Prepare the end-of-day reconciliation report.
7. Return the response to the client.
8. Return HTTP 404 if the store or till is unknown.

## 7. Key Learnings

- Understood how SQL JOINs are used in real-world POS applications.
- Learned how related store, till and transaction data can be retrieved.
- Understood how query parameters filter database records.
- Learned how JOINs support end-of-day reconciliation reports.
- Practised API validation and HTTP error handling.
- Understood the importance of accurate transaction reporting in retail systems.

## 8. Conclusion

This task applies SQL JOIN concepts to a real-world Point of Sale application. The end-of-day reconciliation API combines related database information to generate reconciliation reports for a particular store, till and business date. It also handles unknown store and till references using HTTP 404 responses.