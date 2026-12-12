
# S1-T31 – Inheritance & Method Overriding
## W3D1 – Foundation / Learning Task

### 1. What is Inheritance?

Inheritance is an OOP concept where one class can acquire the properties and methods of another class.

It helps us reuse existing code instead of writing the same code again.

**Example:**
- Parent class: Employee
- Child class: Manager

A Manager is an Employee, so Manager can inherit the attributes and methods of Employee.

### 2. Types of Inheritance

1. Single Inheritance – One child inherits from one parent.
2. Multiple Inheritance – One child inherits from multiple parents.
3. Multilevel Inheritance – A child class inherits from another child class.
4. Hierarchical Inheritance – Multiple child classes inherit from one parent.
5. Hybrid Inheritance – Combination of different inheritance types.

### 3. The super() Function

`super()` is used to access methods from the parent class.

It is commonly used inside a child class constructor to initialize parent attributes.

**Example:**

```python
class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary


class Manager(Employee):
    def __init__(self, name, salary, department):
        super().__init__(name, salary)
        self.department = department


manager = Manager("Arun", 50000, "IT")
print(manager.name)
print(manager.salary)
print(manager.department)
```

### 4. What is Method Overriding?

Method overriding happens when a child class provides its own implementation of a method already defined in the parent class.

It allows different child classes to behave differently.

**Example:**

```python
class Employee:
    def calculate_salary(self):
        return 30000


class Engineer(Employee):
    def calculate_salary(self):
        return 50000


employee = Employee()
engineer = Engineer()

print(employee.calculate_salary())
print(engineer.calculate_salary())
```

### 5. Inheritance and Method Overriding Together

Inheritance allows a child class to reuse parent functionality.

Method overriding allows the child class to customize that functionality.

### 6. Method Resolution Order (MRO)

MRO defines the order in which Python searches for methods when a class uses inheritance.

We can view the MRO using:

```python
print(ClassName.__mro__)
```

It is especially important in multiple inheritance.

### 7. What is a Mixin?

A mixin is a class that provides an additional feature or reusable method to another class.

It is generally not intended to be used as a standalone object.

**Example:**

```python
class BonusMixin:
    def calculate_bonus(self):
        return 5000
```

Another class can inherit from this mixin to use its functionality.

### 8. Polymorphism

Polymorphism means one interface can have different implementations.

For example, different Employee subclasses can have their own `calculate_salary()` method.

A common payroll function can call the same method on different employee objects.

### 9. Key Differences

| Inheritance | Method Overriding |
|---|---|
| Reuses parent class functionality | Changes inherited method behavior |
| Creates a parent-child relationship | Defines a method again in the child |
| Supports code reuse | Supports polymorphism |

### 10. Real-Time Example

In a company payroll system:

- Employee is the base class.
- Manager, Engineer, and Intern are employee types.
- Each employee type can calculate salary differently.
- A Consultant can inherit Engineer functionality and use an additional mixin.
- A common payroll function can calculate salaries for all employee types.

