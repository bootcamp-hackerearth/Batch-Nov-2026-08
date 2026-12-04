# W1D2 – Guided Hands-on Task: CLI Expense Tracker (S1-T05)

## 1. Scrum Roles & Events Review
- **Product Owner (PO):** Prioritizes the CLI Expense Tracker backlog based on user value (adding expenses first, then viewing/filtering, then totals).
- **Scrum Master:** Keeps ceremonies time-boxed and resolves environment/Git blockers.
- **Developers:** Write clean Python CLI code, add `pytest` unit tests, and verify Acceptance Criteria.
- **Sprint Flow:** Sprint Planning (pick top stories) → Daily Stand-up (15-min sync) → Sprint Review (demo working CLI) → Sprint Retrospective (process improvements).

---

## 2. Five User Stories with Acceptance Criteria (CLI Expense Tracker)

### US-01: Add a New Expense
- **User Story:** As a user, I want to add an expense with a title, category, and amount via the CLI so that I can record my daily spending.
- **Acceptance Criteria:**
  1. Running `add` with a valid title, category, and positive amount (`> 0`) saves the expense with an auto-incremented ID and date.
  2. Entering a zero or negative amount raises a clear validation error without saving.
  3. The newly added expense is immediately persisted and retrievable.

### US-02: View All Recorded Expenses
- **User Story:** As a user, I want to list all recorded expenses in a readable format so that I can review my spending history.
- **Acceptance Criteria:**
  1. Running `list` displays ID, date, category, title, and formatted amount for every saved expense.
  2. When no expenses exist, the CLI prints a friendly `"No expenses recorded yet."` message.

### US-03: Filter Expenses by Category
- **User Story:** As a user, I want to filter expenses by category (e.g., `Food`, `Transport`) so that I can see where my money goes.
- **Acceptance Criteria:**
  1. Filtering by a category returns only matching expenses (case-insensitive).
  2. If no expenses match the category, an empty list / clear message is returned without crashing.

### US-04: Calculate Total & Category-Wise Spending
- **User Story:** As a user, I want to view the total amount spent overall and per category so that I can track my budget.
- **Acceptance Criteria:**
  1. Total spending accurately sums all recorded expense amounts rounded to 2 decimal places.
  2. Category summary groups expenses by category and displays each category's subtotal.

### US-05: Delete an Expense by ID
- **User Story:** As a user, I want to delete an incorrect expense entry using its ID so that my expense records stay accurate.
- **Acceptance Criteria:**
  1. Providing an existing expense ID removes that record and confirms deletion.
  2. Providing a non-existent ID returns a clear `"Expense ID not found"` message without modifying other records.

---

## 3. Mock Daily Stand-up & Sprint Retrospective

### Mock Daily Stand-up (15-Min Sync)
- **Yesterday:** Completed `W1D1` Git setup (`RET-CP-02` TDD structure) and `S1-T04` Agile & Scrum Essentials study notes.
- **Today:** Wrote 5 user stories for the CLI Expense Tracker, configured a 4-column GitHub Projects board (`Backlog`, `To Do`, `Doing`, `Done`), and implemented + tested `US-01` through `US-05` in Python.
- **Blockers:** None.

### Short Sprint Retrospective
- **What Went Well:** Writing clear Acceptance Criteria before coding made writing `pytest` test cases straightforward and prevented edge-case bugs (like negative amounts).
- **What Could Be Improved:** Breaking stories into smaller, single-feature commits earlier makes PR reviews easier to follow.
- **Action Item for Next Sprint (`RET-CP-02`):** Write Acceptance Criteria and unit test stubs for every POS domain story (`totals.py`, `discounts.py`) before implementing the logic.
