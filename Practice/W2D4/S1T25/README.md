# W2D4 – S1-T25: Classes & Objects (OOP Introduction)

## Objective
To understand the basic concepts of Object-Oriented Programming using Python classes and objects.

## What is OOP?
OOP stands for Object-Oriented Programming. It is a programming approach where we organize code using classes and objects.

## What is a Class?
A class is a blueprint used to create objects.

## What is an Object?
An object is an instance of a class.

## Important Concepts

1. **Class:** Blueprint for creating objects.
2. **Object:** Instance of a class.
3. **Attributes:** Variables that store object information.
4. **Methods:** Functions defined inside a class.
5. **self:** Refers to the current object.
6. **__init__():** Special method used to initialize object values.

## Simple Example

class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

product1 = Product("Rice", 50)

print(product1.name)
print(product1.price)


## Benefits of OOP

- Organizes code clearly.
- Allows code reuse.
- Makes programs easier to maintain.
- Keeps related data and functions together.

## Result
Understood the basic concepts of classes, objects, attributes, methods, self and __init__() with a practical POS example.