# RET-CP-02 – POS & In-Store Transaction Management

## Problem Statement

Retail stores require a reliable Point of Sale (POS) system to manage in-store transactions efficiently. The system should support sales, returns, discounts, multiple payment methods, and transaction management.

The application aims to provide a POS solution that allows store employees to process sales and returns, apply authorized discounts, and maintain accurate transaction records.

It should also support offline transaction processing during network outages and synchronize pending transactions with the central system once connectivity is restored.

## Project Objectives

- Process customer sales and returns.
- Support transactions with and without receipts.
- Manage discounts and approval permissions.
- Handle multiple payment methods.
- Support offline transaction processing.
- Synchronize offline transactions with the central system.
- Generate end-of-day reconciliation reports.

## Project Structure

```text
pos/
├── till/
├── central/
├── domain/
├── sync/
├── reports/
├── tests/
│   ├── unit/
│   └── integration/
└── data/
    └── sample/
```

## Technology

- Python
- Git and GitHub
- SQLite
- Unit and Integration Testing

## Project Type

POD Capstone Project – RET-CP-02

