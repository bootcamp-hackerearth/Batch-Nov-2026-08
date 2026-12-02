print("Employee Management System")
print()

print("Creating Employee and Manager objects :-  ")
class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary


class Manager(Employee):
    def __init__(self, name, salary):
        super().__init__(name, salary)


e1 = Employee("Gokul", 20000)
m1 = Manager("Rama", 40000)

print(e1.name, e1.salary)
print(m1.name, m1.salary)
print()


print("Creating Engineer and Intern objects :-  ")
class Engineer(Employee):
    def calculate_salary(self):
        return self.salary + 10000


class Intern(Employee):
    def calculate_salary(self):
        return self.salary + 5000


eng = Engineer("Ravi", 30000)
intern = Intern("Kumar", 10000)

print("Engineer Salary:", eng.calculate_salary())
print("Intern Salary:", intern.calculate_salary())
print()


print("Creating Consultant object with multiple inheritance :-  ")
class Bonus:
    def show_bonus(self):
        print("Consultant Bonus: 5000")


class Consultant(Engineer, Bonus):
    pass


c1 = Consultant("Sam", 35000)

print("Consultant Salary:", c1.calculate_salary())
c1.show_bonus()

print(Consultant.__mro__)
print()


print("Demonstrating polymorphism with a payroll function :- ")
def payroll(employee):
    print(employee.name, "Salary:", employee.calculate_salary())


payroll(eng)
payroll(intern)
payroll(c1)