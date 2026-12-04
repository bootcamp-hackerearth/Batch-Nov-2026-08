
class Employee:
    def __init__(self, name, basic_salary):
        self.name = name
        self.basic_salary = basic_salary

    def calculate_salary(self):
        return self.basic_salary


class Engineer(Employee):
    def calculate_salary(self):
        return self.basic_salary + 10000


class BenefitsMixin:
    def calculate_benefits(self):
        return 5000

    def display_benefits(self):
        print("Benefits:", self.calculate_benefits())


class Consultant(Engineer, BenefitsMixin):
    def calculate_salary(self):
        return super().calculate_salary() + self.calculate_benefits()


consultant = Consultant("Kumar", 50000)

print("Name:", consultant.name)
print("Basic Salary:", consultant.basic_salary)
print("Final Salary:", consultant.calculate_salary())

consultant.display_benefits()

print("\nMethod Resolution Order:")
for cls in Consultant.__mro__:
    print(cls.__name__)
