class Employee:
    def __init__(self, name, emp_id, salary):
        self.name = name
        self.emp_id = emp_id
        self.salary = salary

    def display(self):
        print("Name:", self.name)
        print("Employee ID:", self.emp_id)
        print("Salary:", self.salary)


class Manager(Employee):
    def __init__(self, name, emp_id, salary, department):
        super().__init__(name, emp_id, salary)
        self.department = department

    def display(self):
        super().display()
        print("Department:", self.department)

class Engineer(Employee):
    def calculate_salary(self):
        return self.salary + 10000


class Intern(Employee):
    def calculate_salary(self):
        return self.salary + 3000


class ConsultantMixin:
    def consultant_details(self):
        print("Consultant: External Project Support")


class Consultant(Engineer, ConsultantMixin):
    pass

def payroll(employee):
    print(employee.name, "Salary:", employee.calculate_salary())

engineer = Engineer("Arun", 101, 40000)
intern = Intern("Priya", 102, 15000)
consultant = Consultant("David", 103, 50000)

payroll(engineer)
payroll(intern)
payroll(consultant)

# consultant = Consultant("David", 105, 50000)

# consultant.display()
# print("Salary:", consultant.calculate_salary())

# consultant.consultant_details()

# print("MRO:")
# print(Consultant.__mro__)


# emp1 = Employee("Arun", 101, 30000)
# mgr1 = Manager("Priya", 102, 60000, "IT")
# eng1 = Engineer("Vikram", 103, 40000)
# intern1 = Intern("Sneha", 104, 20000)

# emp1.display()

# print()

# mgr1.display()

# print()

# eng1.display()
# print("Calculated Salary:", eng1.calculate_salary())

# print()
# intern1.display()
# print("Calculated Salary:", intern1.calculate_salary())