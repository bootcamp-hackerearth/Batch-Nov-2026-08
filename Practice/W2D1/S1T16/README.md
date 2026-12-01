# W2D1 – Lists, Tuples, Sets & Dictionaries (S1-T16)

## 1. Introduction

Python provides different data structures to store and manage multiple values.

The four important data structures are:
- List
- Tuple
- Set
- Dictionary

These data structures help us organize and access data easily in the RET-CP-02 POS application.

## 2. List

**What is a List?**

A list is used to store multiple values in a single variable.

**Key points:**
- Ordered collection.
- Allows duplicate values.
- Mutable (can be changed).
- Uses square brackets `[]`.

**Example:**
```python
products = ["Rice", "Milk", "Bread"]

products.append("Sugar")
print(products)
```

**Output:**
```text
['Rice', 'Milk', 'Bread', 'Sugar']
```

**Why is it used?**

To store multiple items and modify them whenever needed.

**RET-CP-02 Application:**

A cashier can use a list to store all products added to a customer's shopping cart.

## 3. Tuple

**What is a Tuple?**

A tuple is used to store multiple values that should not be changed.

**Key points:**
- Ordered collection.
- Allows duplicate values.
- Immutable (cannot be changed).
- Uses parentheses `()`.

**Example:**
```python
product = ("P101", "Rice", 50)

print(product)
print(product[0])
```

**Output:**
```text
('P101', 'Rice', 50)
P101
```

**Why is it used?**

To store fixed information that should remain unchanged.

**RET-CP-02 Application:**

To store fixed product details such as product ID, product name and unit price.

## 4. Set

**What is a Set?**

A set is used to store unique values without duplicates.

**Key points:**
- Unordered collection.
- Does not allow duplicate values.
- Mutable (can add or remove values).
- Uses curly brackets `{}`.

**Example:**
```python
categories = {"Food", "Clothing", "Food", "Electronics"}

print(categories)
```

**Output:**

```text
{'Food', 'Clothing', 'Electronics'}
```

*Note: The output order may vary.*

**Why is it used?**

To remove duplicate values and maintain unique items.

**RET-CP-02 Application:**

To maintain unique product categories or unique product IDs in a shopping cart.

## 5. Dictionary

**What is a Dictionary?**

A dictionary stores data in key-value pairs.

**Key points:**
- Stores data as key-value pairs.
- Keys must be unique.
- Mutable (can be changed).
- Uses curly brackets `{}`.

**Example:**
```python
product = {
    "product_id": "P101",
    "name": "Rice",
    "price": 50
}

print(product["name"])
print(product["price"])
```

**Output:**
```text
Rice
50
```

**Why is it used?**

To store related information using meaningful keys and access values easily.

**RET-CP-02 Application:**

To store product details such as product ID, name, quantity and price.

## 6. Difference Between List, Tuple, Set and Dictionary

|  Feature   |  List | Tuple |    Set   |   Dictionary  |

| Syntax     | `[]`  | `()`  |  `{}`    | `{key:value}`   |
| Ordered    | Yes   | Yes   | No       | Yes             |
| Duplicates | Yes   | Yes   | No       | Keys are unique |
| Mutable    | Yes   | No    | Yes      | Yes             |
| Access     | Index | Index | No index | Key             |

## 7. Practical Example – RET-CP-02

In a POS application, these data structures can be used together.


# List - Store cart items
cart = ["Rice", "Milk", "Bread"]

# Tuple - Store fixed product details
product = ("P101", "Rice", 50)

# Set - Store unique product categories
categories = {"Food", "Clothing", "Food"}

# Dictionary - Store product information
product_details = {
    "product_id": "P101",
    "name": "Rice",
    "quantity": 2,
    "price": 50
}

print("Cart:", cart)
print("Product:", product)
print("Categories:", categories)
print("Product Details:", product_details)


## 8. Conclusion

Lists, Tuples, Sets and Dictionaries are important Python data structures.

- List: Stores multiple values that can be modified.
- Tuple: Stores fixed values.
- Set: Stores unique values.
- Dictionary: Stores information in key-value pairs.

These data structures help us manage products, shopping carts and transaction information in the RET-CP-02 POS application.