# Inventory Stock Adjustment API

Adds or removes stock for one SKU in one store and keeps a history of every change.

## Endpoint
| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/inventory/stock-adjustments` | Stock IN (add) or OUT (remove) for a store + SKU |

## Request (JSON)
| Field | Type | Rule |
|---|---|---|
| store_id | string | required |
| sku_id | string | required |
| adjustment_type | string | `IN` or `OUT` (case-insensitive) |
| quantity | integer | whole number, 1 or more (not a boolean, not a decimal) |
| reason | string | required, not blank |
| adjusted_by | string | required, not blank |

```json
{
  "store_id": "STORE001",
  "sku_id": "SKU001",
  "adjustment_type": "IN",
  "quantity": 50,
  "reason": "New stock received",
  "adjusted_by": "Anne"
}
```

## Success response: 200
```json
{
  "inventory_id": "7c1f...-uuid",
  "store_id": "STORE001",
  "sku_id": "SKU001",
  "adjustment_id": "a93d...-uuid",
  "adjustment_type": "IN",
  "quantity": 50,
  "available_quantity": 150
}
```

## Validation rules and errors
Every error is `{"error": "message"}`.

| Status | When | Message |
|---|---|---|
| 400 | body is not a JSON object | invalid json body |
| 400 | `adjustment_type` missing or not IN/OUT | Adjustment type must be IN or OUT. |
| 400 | `quantity` missing, 0, negative, decimal or not a number | Quantity must be a positive integer. |
| 400 | `store_id` or `sku_id` missing | Store ID and SKU ID are required. |
| 400 | `reason` missing or blank | Reason is required. |
| 400 | `adjusted_by` missing or blank | Adjusted by is required. |
| 404 | no inventory row for this store + SKU | Inventory not found for this store and SKU. |
| 422 | OUT quantity is more than the available stock | Insufficient stock available. |
| 500 | unexpected error | internal server error |

A failed request changes nothing: the stock stays the same and no history row is written.

## Database
- `inventory` (inventory_id PK, store_id, sku_id, available_quantity, updated_at): unique on (store_id, sku_id), CHECK available_quantity >= 0.
- `stock_adjustment` (adjustment_id PK, inventory_id FK, adjustment_type, quantity, reason, adjusted_by, created_at): CHECK type IN ('IN','OUT') and quantity > 0.
- The inventory row is locked with `SELECT ... FOR UPDATE`, so two simultaneous OUT requests cannot take the same stock. The stock change and the history row are committed together, or both are rolled back.

## Setup
```powershell
cd team-inventory-stock-adjustment
python -m venv .venv; .venv\Scripts\activate
pip install -r requirements.txt
```
Create `.env` (never commit it):
```
DATABASE_URL=mysql+pymysql://USER:PASSWORD@localhost:3306/inventory_db
```
Create the database in MySQL: `CREATE DATABASE inventory_db CHARACTER SET utf8mb4;`
```powershell
flask --app run:app db upgrade
```
Add test data (MySQL):
```sql
INSERT INTO inventory (inventory_id, store_id, sku_id, available_quantity, updated_at)
VALUES (UUID(), 'STORE001', 'SKU001', 100, NOW());
```
Start the API:
```powershell
python run.py        # http://127.0.0.1:5000
```

## Testing
**Automated** (uses an in-memory SQLite database, no MySQL needed):
```powershell
python -m pytest -q
```
**Postman:** import `Postman/Inventory_Stock_Adjustment.postman_collection.json`. It has `baseUrl` set to `http://127.0.0.1:5000`. Run the requests in order (or use Runner). Each request has tests for the status code and JSON body. Start from 100 units of STORE001/SKU001.

| # | Request | Expected |
|---|---|---|
| 1 | Stock IN | 200, available_quantity increases |
| 2 | Stock OUT | 200, available_quantity decreases |
| 3 | Invalid quantity | 400 |
| 4 | Insufficient stock | 422 |
| 5 | Missing inventory | 404 |

**Check MySQL:**
```sql
SELECT * FROM inventory;
SELECT * FROM stock_adjustment ORDER BY created_at DESC;
```