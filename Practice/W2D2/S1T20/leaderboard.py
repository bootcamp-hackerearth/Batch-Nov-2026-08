
from collections import namedtuple

Student = namedtuple("Student", ["name", "score"])

students = [
    Student("Arun", 85),
    Student("Priya", 95),
    Student("Kumar", 75),
    Student("Divya", 90),
    Student("Ravi", 80)
]

leaderboard = sorted(
    students,
    key=lambda student: student.score,
    reverse=True
)

print("Leaderboard:")

for rank, student in enumerate(leaderboard, start=1):
    print(rank, student.name, student.score)
