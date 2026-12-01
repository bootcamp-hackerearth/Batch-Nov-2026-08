from collections import defaultdict

employees = [
    ("Arun", "HR"),
    ("Priya", "IT"),
    ("Kumar", "HR"),
    ("Ravi", "IT"),
    ("Anu", "Sales")
]

groups = defaultdict(list)

for name, department in employees:
    groups[department].append(name)

for department, names in groups.items():
    print(department, ":", names)