
# W2D4 – Classes & Objects (OOP Introduction)

## S1-T25 – Foundation / Learning Task

## 1. Introduction to OOP

OOP stands for Object-Oriented Programming.

It is a programming approach where we organize code using classes and objects.

**Example:** In a library application, Book can be a class, and each individual book can be an object.

## 2. What is a Class?

A class is a blueprint or template used to create objects.

```python
class Book:
    title = "Python Basics"
    author = "John"
```

Here, `Book` is a class.

## 3. What is an Object?

An object is an instance of a class.

```python
class Book:
    pass

book1 = Book()
book2 = Book()
```

Here, `book1` and `book2` are two separate objects created from the `Book` class.

## 4. Attributes and Methods

- **Attributes:** Variables that store data about an object.
- **Methods:** Functions defined inside a class to perform operations.

```python
class Book:
    def __init__(self, title, author):
        self.title = title
        self.author = author

    def display(self):
        print(self.title, self.author)


book1 = Book("Python Basics", "John")
book1.display()
```

## 5. Understanding self and __init__()

- `self` refers to the current object.
- `__init__()` is the initializer method. It runs automatically when an object is created.
- `self.title` and `self.author` store values separately for each object.

## 6. Class Attributes and Instance Attributes

### Class Attribute

A class attribute is shared by all instances of a class.

### Instance Attribute

An instance attribute belongs to an individual object.

```python
class Book:
    category = "Education"

    def __init__(self, title):
        self.title = title
```

Here:
- `category` is a class attribute.
- `title` is an instance attribute.

## 7. Class Method

A class method works with the class rather than a particular object.

It uses the `@classmethod` decorator and receives `cls` as its first parameter.

```python
class Book:
    def __init__(self, title):
        self.title = title

    @classmethod
    def create_book(cls, title):
        return cls(title)
```

Class methods are commonly used as alternative constructors.

## 8. Static Method

A static method is a utility function defined inside a class.

It uses the `@staticmethod` decorator and does not require `self` or `cls`.

```python
class Book:
    @staticmethod
    def is_valid_year(year):
        return year > 0
```

## 9. Important OOP Concepts

| Concept | Meaning |
|---|---|
| Class | Blueprint for creating objects |
| Object | Instance of a class |
| Attribute | Data stored in a class or object |
| Method | Function defined inside a class |
| self | Refers to the current object |
| cls | Refers to the class |
| __init__() | Initializes an object |
| @classmethod | Defines a class method |
| @staticmethod | Defines a static method |
| raise | Raises an exception |
| assert | Checks whether a condition is true |

## 10. Real-Time Applications

- **Library Management:** Book class stores book details.
- **Banking Application:** BankAccount class manages account balance and transactions.
- **Student Management:** Student class stores student information.
- **E-commerce:** Product class stores product details and prices.

## 11. Learning Outcome

After studying this topic, I understand:

- The difference between classes and objects.
- How to create objects using a class.
- How to define attributes and methods.
- The purpose of `self` and `__init__()`.
- The difference between class and instance attributes.
- How class methods and static methods work.
- How to use exceptions and assertions in class-based programs.


