
# W2D5 – OOP Pillars, Modules & Virtual Environments

## S1-T28 – Foundation / Learning Task

## 1. Introduction

OOP stands for Object-Oriented Programming.

It is a programming approach that organizes code using classes and objects.

OOP has four important pillars:

1. Encapsulation
2. Inheritance
3. Polymorphism
4. Abstraction

## 2. Four Pillars of OOP

### 2.1 Encapsulation

Encapsulation means wrapping data and methods inside a class and controlling access to the data.

Example:

```python
class BankAccount:
    def __init__(self, balance):
        self._balance = balance

    @property
    def balance(self):
        return self._balance
```

Here, the balance is accessed through a property instead of being directly modified through the public interface.

**Real-time example:** Protecting a bank account balance from unauthorized changes.

### 2.2 Inheritance

Inheritance allows one class to reuse properties and methods from another class.

Example:

```python
class BankAccount:
    def deposit(self, amount):
        print("Deposit:", amount)


class SavingsAccount(BankAccount):
    pass


account = SavingsAccount()
account.deposit(1000)
```

Here, `SavingsAccount` inherits the `deposit()` method from `BankAccount`.

**Real-time example:** SavingsAccount and CurrentAccount can inherit common features from BankAccount.

### 2.3 Polymorphism

Polymorphism means different classes can use the same method name but perform different operations.

Example:

```python
class Circle:
    def area(self):
        print("Calculating circle area")


class Rectangle:
    def area(self):
        print("Calculating rectangle area")
```

Both classes have an `area()` method, but their implementations can be different.

**Real-time example:** Different payment methods can implement payment processing differently.

### 2.4 Abstraction

Abstraction means hiding internal implementation details and exposing only essential functionality.

Python provides the `abc` module to create abstract classes.

Example:

```python
from abc import ABC, abstractmethod

class Shape(ABC):

    @abstractmethod
    def area(self):
        pass
```

A child class must implement the abstract method before it can be instantiated.

**Real-time example:** A user calls a withdraw method without knowing the internal banking process.

## 3. Properties in Python

A property allows us to access a method like an attribute.

Example:

```python
class BankAccount:
    def __init__(self, balance):
        self._balance = balance

    @property
    def balance(self):
        return self._balance


account = BankAccount(5000)

print(account.balance)
```

Here:

- `@property` converts a method into a property.
- `balance` can be accessed like an attribute.
- Without a setter, the property is read-only through normal attribute assignment.

## 4. Abstract Classes

An abstract class is a blueprint that cannot be instantiated directly.

Python provides the `ABC` class and `@abstractmethod` decorator through the `abc` module.

Example:

```python
from abc import ABC, abstractmethod

class Shape(ABC):

    @abstractmethod
    def area(self):
        pass


class Circle(Shape):
    def area(self):
        return 3.14 * 5 * 5
```

The child class must implement all inherited abstract methods.

## 5. Modules and Packages

### Module

A module is a single Python file containing reusable code.

Example:

```text
calculator.py
```

We can import functions or classes from another module.

```python
from calculator import add
```

### Package

A package is a directory containing related Python modules.

Example:

```text
pos/
    domain/
        models.py
        totals.py
        discounts.py
```

Example import:

```python
from pos.domain.totals import calculate_transaction_totals
```

Packages help organize large projects into smaller and manageable parts.

## 6. Virtual Environments

A virtual environment creates an isolated Python environment for a project.

### Advantages

- Keeps project dependencies separate.
- Prevents package version conflicts.
- Makes project setup easier.
- Helps manage dependencies.

### Create a virtual environment

```powershell
python -m venv venv
```

### Activate in Windows PowerShell

```powershell
.\venv\Scripts\Activate.ps1
```

### Install a package

```powershell
pip install pytest
```

### Save dependencies

```powershell
pip freeze > requirements.txt
```

### Install dependencies from requirements.txt

```powershell
pip install -r requirements.txt
```

## 7. Important Concepts Summary

| Concept | Meaning |
|---|---|
| Encapsulation | Protecting and controlling access to data |
| Inheritance | Reusing parent class functionality |
| Polymorphism | Same interface, different implementations |
| Abstraction | Hiding internal implementation |
| `@property` | Access a method like an attribute |
| `ABC` | Base class for abstract classes |
| `@abstractmethod` | Declares a required method |
| Module | Single Python file |
| Package | Collection of related modules |
| `venv` | Isolated Python environment |
| `requirements.txt` | List of project dependencies |

## 8. Real-Time Applications in RET-CP-02

- **Encapsulation:** Protect transaction and account data.
- **Inheritance:** Reuse common functionality across payment types.
- **Polymorphism:** Different payment methods implement payment processing differently.
- **Abstraction:** Define common interfaces for payment and reporting.
- **Modules:** Organize POS code into domain, sync, reports and tests.
- **Virtual environments:** Keep project dependencies isolated.



