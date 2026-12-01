def add(a: float, b: float) -> float:
   
    return a + b

def subtract(a: float, b: float) -> float:
 
    return a - b

def multiply(a: float, b: float) -> float:
   
    return a * b

def divide(a: float, b: float) -> float:
  
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a / b

for fn in (add, subtract, multiply, divide):
    print(f"{fn.__name__}: {fn.__doc__}")





# Global scope
store_name = "ABC Store"


def local_scope():
    # Local variable
    price = 100
    print("Local variable:", price)


def global_scope():
    global store_name
    store_name = "XYZ Store"
    print("Global variable:", store_name)


def enclosing_scope():
    discount = 10

    def inner_function():
        nonlocal discount
        discount = 20
        print("Nonlocal variable:", discount)

    inner_function()
    print("Enclosing variable:", discount)


# Main program
print("Initial store:", store_name)

local_scope()
global_scope()
enclosing_scope()

print("Updated store:", store_name)



# Get even numbers
numbers = [1, 2, 3, 4, 5]
even = [x for x in numbers if x % 2 == 0]
print("2. Even numbers:", even)

#Create a dictionary of squares
square_dict = {x: x * x for x in numbers}
print("Square dictionary:", square_dict)

# eate a set without duplicates
values = [1, 2, 2, 3, 3, 4]
unique = {x for x in values}
print("7. Unique values:", unique)

# Generator expression
generator = (x * x for x in numbers)
print("10. Generator values:", list(generator))