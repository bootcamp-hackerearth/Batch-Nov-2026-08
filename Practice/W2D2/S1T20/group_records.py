
from collections import defaultdict

employees = [
    {"name": "Arun", "department": "IT"},
    {"name": "Priya", "department": "HR"},
    {"name": "Kumar", "department": "IT"},
    {"name": "Divya", "department": "HR"},
    {"name": "Ravi", "department": "Sales"}
]

grouped_employees = defaultdict(list)

for employee in employees:
    department = employee["department"]
    grouped_employees[department].append(employee["name"])

for department, names in grouped_employees.items():
    print(department, ":", names)
