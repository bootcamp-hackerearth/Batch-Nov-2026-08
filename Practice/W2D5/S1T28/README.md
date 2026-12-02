# S1-T28 – OOP Pillars, Modules & Virtual Environments

## 1. OOP (Object-Oriented Programming)

OOP is a programming method that uses classes and objects to organize code.

### Four OOP Pillars

**1. Encapsulation**
- Keeping data and methods together in a class.
- Used to protect and manage data.
- Example: Transaction class.

**2. Inheritance**
- One class can reuse another class's properties and methods.
- Used to avoid repeating code.
- Example: Manager class inheriting from Employee class.

**3. Polymorphism**
- Same method name can perform different actions.
- Used to make code flexible.
- Example: Cash, Card and UPI payment methods.

**4. Abstraction**
- Hiding internal implementation and showing only necessary details.
- Used to reduce complexity.
- Example: Payment processing in POS.

## 2. Modules

- A module is a Python file containing reusable code.
- It helps organize and reuse functions and classes.
- Example: `totals.py`, `discounts.py` and `returns.py`.

## 3. Packages

- A package is a folder containing related Python modules.
- It helps organize large projects.
- Example: `pos/domain/` is a package in RET-CP-02.
- `__init__.py` helps Python recognize a regular package.

## 4. Virtual Environments

- A virtual environment is a separate Python environment for a project.
- It keeps project packages separate.
- It avoids dependency conflicts.

### Important Commands

Create a virtual environment:

```bash
python -m venv venv
```

Activate in Windows Git Bash:

```bash
source venv/Scripts/activate
```

Install a package:

```bash
pip install python-dotenv
```

Check installed packages:

```bash
pip list
```

Deactivate:

```bash
deactivate
```

## 5. Important Terms

|        Term         |              Meaning             |  

|       Class         | Blueprint for creating objects   |
|       Object        | Instance of a class              |
|       Module        | Python file                      |
|       Package       | Folder containing modules        |
|       Import        | Reusing code from another module |
|        pip          | Python package installer         |
|     Dependency      | Package required by a project    |
| Virtual Environment | Separate Python environment      |

