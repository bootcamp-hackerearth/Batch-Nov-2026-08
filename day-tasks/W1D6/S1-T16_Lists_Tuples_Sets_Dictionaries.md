
# S1-T16 – W2D1
# Lists, Tuples, Sets & Dictionaries

## 1. Introduction

Python provides four important collection data types:
- List
- Tuple
- Set
- Dictionary

They help us store and manage multiple values in a program.

## 2. List

A list stores multiple values in a single variable.

- Lists are ordered.
- Lists are mutable (we can change them).
- Duplicate values are allowed.
- Lists use square brackets [].

Example:

```python
products = ["Rice", "Milk", "Bread"]

products.append("Sugar")
products.remove("Milk")

print(products)
```

Output:
```text
['Rice', 'Bread', 'Sugar']
```

RET-CP-02 usage:
Lists can store multiple items in a shopping cart or transaction.

## 3. Tuple

A tuple stores multiple values but cannot be changed after creation.

- Tuples are ordered.
- Tuples are immutable.
- Duplicate values are allowed.
- Tuples use parentheses ().

Example:

```python
store_details = ("S001", "Main Store", "Salem")

print(store_details[0])
```

Output:
```text
S001
```

RET-CP-02 usage:
Tuples can store fixed values such as store details or coordinates.

## 4. Set

A set stores unique values.

- Sets do not allow duplicates.
- Sets are mutable.
- Sets are unordered.
- Sets use curly brackets {}.

Example:

```python
product_ids = {"P101", "P102", "P101", "P103"}

print(product_ids)
```

Output:
```text
{'P101', 'P102', 'P103'}
```

RET-CP-02 usage:
Sets can help identify unique product IDs and avoid duplicate entries.

## 5. Dictionary

A dictionary stores data in key-value pairs.

- Dictionaries are mutable.
- Keys must be unique.
- Values can be changed.
- Dictionaries use curly brackets {}.

Example:

```python
product = {
    "sku_id": "P101",
    "name": "Rice",
    "price": 50
}

product["price"] = 55

print(product["name"])
print(product["price"])
```

Output:
```text
Rice
55
```

RET-CP-02 usage:
Dictionaries can represent product information, inventory records and transaction details.

## 6. Difference Between Collections

| Collection | Ordered | Mutable | Duplicates |
|---|---|---|---|
| List | Yes | Yes | Allowed |
| Tuple | Yes | No | Allowed |
| Set | No | Yes | Not allowed |
| Dictionary | Insertion order | Yes | Keys are unique |

## 7. Important Operations

- List: append(), remove(), pop(), sort()
- Tuple: count(), index()
- Set: add(), remove(), union(), intersection()
- Dictionary: keys(), values(), items(), get(), update(), pop()

## 8. Application in RET-CP-02

These collections are useful in the POS application:

1. List – stores transaction items.
2. Tuple – stores fixed configuration values.
3. Set – maintains unique product IDs.
4. Dictionary – stores product and inventory details.

## 9. Learning Outcome

I learned how to use Lists, Tuples, Sets and Dictionaries to store and manage data in Python. These concepts will help me implement inventory management and transaction-related features in RET-CP-02.
