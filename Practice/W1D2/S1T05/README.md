# Guided Hands-on Task: CLI Expense Tracker

## 1. Scrum Roles and Events

### Scrum Roles

- Product Owner: Decides the important features and prioritizes the tasks.
- Scrum Master: Helps the team follow Scrum practices and removes blockers.
- Developers: Develop, test, and deliver the application.

### Scrum Events

1. Sprint Planning: Decide which tasks should be completed in the sprint.
2. Daily Stand-up: Discuss yesterday's work, today's plan, and blockers.
3. Sprint Review: Demonstrate the completed features.
4. Sprint Retrospective: Discuss what went well and what can be improved.

ID	    Feature	           Purpose
US-01	Add Expense	       Record a new expense
US-02	View Expenses	   See all recorded expenses
US-03	Search Expense	   Find expenses by category
US-04	Delete Expense	   Remove an incorrect expense
US-05	Monthly Summary	   Calculate monthly spending

## 2. User Stories and Acceptance Criteria

### US-01: Add a New Expense

**User Story:**

As a user, I want to add an expense with a description, amount, category, and date so that I can track my daily spending.

**Acceptance Criteria:**

1. The user can enter an expense description, amount, category, and date.
2. The system accepts only positive numeric amounts.
3. The system rejects zero and negative amounts.
4. The expense is saved locally.
5. Each expense gets a unique ID.

### US-02: View All Expenses

**User Story:**

As a user, I want to view all my recorded expenses so that I can keep track of my spending.

**Acceptance Criteria:**

1. The system displays all saved expenses.
2. Each expense displays its ID, description, category, date, and amount.
3. The newest expenses are displayed first.
4. The system displays a friendly message if no expenses are available.

ID   Description    Category    Amount
1    Lunch          Food        ₹150
2    Petrol         Transport   ₹500
3    Movie          Entertainment ₹200

Total Expenses: ₹850

### US-03: Filter Expenses by Category

**User Story:**

As a user, I want to filter expenses by category so that I can easily find my spending in a particular category.

**Acceptance Criteria:**

1. The user can enter a category name.
2. The system displays only expenses belonging to that category.
3. Category matching should not depend on uppercase or lowercase letters.
4. If no expenses match, the system displays a friendly message.

Expenses - 
- Lunch – Food – ₹150
- Petrol – Transport – ₹500
- Dinner – Food – ₹200

### US-04: Delete an Expense

**User Story:**

As a user, I want to delete an expense using its ID so that I can remove incorrect expense records.

**Acceptance Criteria:**

1. The user can enter the ID of an expense to delete.
2. The system deletes the expense if the ID exists.
3. The system displays a confirmation message after deletion.
4. If the ID does not exist, the system displays an appropriate error message.
5. Other expense records should remain unchanged.

Enter Expense ID to delete: 2
Expense deleted successfully!

### US-04: Delete an Expense

**User Story:**

As a user, I want to delete an expense using its ID so that I can remove incorrect expense records.

**Acceptance Criteria:**

1. The user can enter the ID of an expense to delete.
2. The system deletes the expense if the ID exists.
3. The system displays a confirmation message after deletion.
4. If the ID does not exist, the system displays an appropriate error message.
5. Other expense records should remain unchanged.

Monthly Expense Summary
Month: November 2026

Total Expenses: ₹5,500
Number of Transactions: 12