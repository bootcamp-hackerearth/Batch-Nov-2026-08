# RET-CP-02: Retail Point-of-Sale (POS) & In-Store Transaction Management

## Problem Statement
Retail stores require a fast, reliable, and auditable Point-of-Sale (POS) system to manage in-store checkout workflows, barcode/SKU item lookups, tax and discount calculations, receipt generation, and end-of-day cash drawer reconciliation. Legacy manual billing leads to checkout bottlenecks, pricing discrepancies, inventory mismatches, and delayed financial reporting.

## Project Objective
Build a modular Python-based POS and in-store transaction management system supporting:
- **Cashier Journey:** Fast item scanning, cart management, tax/discount calculation, payment processing, and receipt generation.
- **Store Manager Journey:** Inventory visibility, void/refund approvals, and shift/register monitoring.
- **Finance Journey:** Accurate daily sales summaries, tax breakdowns, and transaction audit trails.

## Repository Structure (TDD Section 20)

```text
pos/
├── till/
├── central/
├── domain/
│   ├── totals.py
│   ├── tenders.py
│   ├── discounts.py
│   └── returns.py
├── sync/
├── reports/
│   └── reconciliation.py
├── tests/
│   ├── unit/
│   └── integration/
└── data/
    └── sample/
        └── sample_sku.csv
## Sprint 1 – W1D1 Status
- **Branch:** feature/repo-setup
- **Completed:** Pod Git repository setup, TDD Section 20 folder hierarchy, sample SKU seed file, and Problem Statement documentation.
