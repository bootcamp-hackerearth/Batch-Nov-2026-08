
class Employee:
    def __init__(self, name, basic_salary):
        self.name = name
        self.basic_salary = basic_salary

    def calculate_salary(self):
        return self.basic_salary


class Manager(Employee):
    def calculate_salary(self):
        return self.basic_salary + 20000


class Engineer(Employee):
    def calculate_salary(self):
        return self.basic_salary + 10000


class Intern(Employee):
    def calculate_salary(self):
        return 15000


class BenefitsMixin:
    def calculate_benefits(self):
        return 5000


class Consultant(Engineer, BenefitsMixin):
    def calculate_salary(self):
        return super().calculate_salary() + self.calculate_benefits()


def process_payroll(employees):
    print("----- PAYROLL REPORT -----")

    for employee in employees:
        salary = employee.calculate_salary()
        print(f"{employee.name}: Rs. {salary}")


employees = [
    Employee("Arun", 30000),
    Manager("Priya", 60000),
    Engineer("Kumar", 40000),
    Intern("Divya", 10000),
    Consultant("Ravi", 50000),
]

process_payroll(employees)
