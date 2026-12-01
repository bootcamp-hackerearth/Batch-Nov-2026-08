
class Employee:
    def __init__(self, name, employee_id, salary):
        self.name = name
        self.employee_id = employee_id
        self.salary = salary

    def display_details(self):
        print("Employee Name:", self.name)
        print("Employee ID:", self.employee_id)
        print("Salary:", self.salary)


class Manager(Employee):
    def __init__(self, name, employee_id, salary, department):
        super().__init__(name, employee_id, salary)
        self.department = department

    def display_details(self):
        super().display_details()
        print("Department:", self.department)


employee = Employee("Arun", "EMP101", 30000)

manager = Manager("Priya", "MGR101", 60000, "IT")

print("--- Employee Details ---")
employee.display_details()

print("\n--- Manager Details ---")
manager.display_details()
