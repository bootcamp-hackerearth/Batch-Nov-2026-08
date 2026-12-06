# RET-CP-02 | POS & In-Store Transaction Management (Pod 08)

A Python-based Point of Sale (POS) transaction core supporting in-store sales, discounts with manager overrides, receipt/no-receipt returns, split tenders, offline queueing, batch synchronisation, voiding, and end-of-day reconciliation.

## Problem Statement
Store POS terminals often fail when central connectivity drops, and inconsistent till-level discount/return enforcement leads to revenue loss and reconciliation gaps. This project keeps stores transacting safely offline, enforces exact business rules at every till, and reconciles all transactions without duplication.

## Features Implemented (Sprint 1)
| ID | Feature | Summary |
| :--- | :--- | :--- |
| **F-01** | Create a sale | 1+ lines, 1+ tenders, idempotent on `txn_id` |
| **F-02** | Discounts | Up to 10% line / 15% total; manager PIN + reason code logged above limit |
| **F-03** | Returns with receipt | Quantity <= remaining sold, within 30 days of `business_date` |
| **F-04** | Returns without receipt | Customer mobile required, ₹2,000/day cap, manager PIN above ₹1,000 |
| **F-05** | Tenders | Cash, card (gateway token only), UPI, gift card; cash change only |
| **F-06** | Offline operation | Local queue during outage; max 5,000 txns or 4 hours (blocks card/UPI after limit) |
| **F-07** | Synchronisation | Batch sync (up to 500 txns) with `txn_id` deduplication |
| **F-08** | End-of-day reconciliation | `sum(grand_total) - sum(refunds) == sum(tenders) - change` |
| **F-09** | Void | Same-business-day manager void logged in `approval_log` |

## Key Business & Security Rules (`R-01`–`R-08`)
- **Paise Integer Math (`R-06`):** All money amounts are stored and computed in integer paise internally and formatted to 2 decimals for display.
- **PCI-DSS Scope (`R-07`):** Full 13–16 digit card numbers are never stored, logged, or sent to the central service — only payment gateway tokens (or gift card last 4 digits).
- **Exact Tender Settlement (`R-08`):** A sale completes only when `sum(tenders) - change == grand_total`.

## Project Structure (TDD Section 20)
```text
pos/
├── config.py           # Environment-backed till configuration (TDD Sec 19)
├── domain/             # Models, totals, tenders, discounts, returns, exceptions
├── till/               # Sale service, void service, local offline queue
├── sync/               # Batch deduplication and sync client
├── reports/            # End-of-day reconciliation
├── data/sample/        # Sample SKU catalog (sample_sku.csv)
└── tests/unit/         # Automated pytest suite (T-01 to T-08)
```

## Quick Start (On a Member Branch)
```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
python -m pytest -v
```

## Pod 08 Member Branches
| Member | Branch |
| :--- | :--- |
| Abel Jorlin | `abel-day-tasks` |
| Amirtha | `amirtha-day-tasks` |
| Anne | `anne-day-tasks` |
| Gokul | `gokul-day-tasks` |
| Kiruthihashree | `kiruthihashree-day-tasks` |

## Project Status
Sprint 1 Complete — Python Core & `pytest` Acceptance Suite (`T-01`–`T-08`)
