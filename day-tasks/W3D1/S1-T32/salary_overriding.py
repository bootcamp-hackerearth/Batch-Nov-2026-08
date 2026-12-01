
class Employee:
    def __init__(self, name, basic_salary):
        self.name = name
        self.basic_salary = basic_salary

    def calculate_salary(self):
        return self.basic_salary


class Engineer(Employee):
    def calculate_salary(self):
        bonus = 10000
        return self.basic_salary + bonus


class Intern(Employee):
    def calculate_salary(self):
        stipend = 15000
        return stipend


engineer = Engineer("Arun", 40000)
intern = Intern("Priya", 10000)

print("Engineer:", engineer.name)
print("Engineer Salary:", engineer.calculate_salary())

print("\nIntern:", intern.name)
print("Intern Salary:", intern.calculate_salary())
