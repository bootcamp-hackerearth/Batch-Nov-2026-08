
from collections import defaultdict

# Employee records
employees = [
    ("Arun", "HR"),
    ("Bala", "IT"),
    ("Kumar", "HR"),
    ("Priya", "IT"),
    ("Divya", "Finance"),
    ("Ravi", "Finance"),
]

# Group employees by department
department_groups = defaultdict(list)

for name, department in employees:
    department_groups[department].append(name)

# Display grouped records
print("Employees Grouped by Department:")

for department, names in department_groups.items():
    print(department, ":", names)
