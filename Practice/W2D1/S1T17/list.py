import copy

# 1. List Operations
items = ["Apple", "Banana", "Mango"]
items.append("Orange")       # Add item
items.remove("Banana")       # Remove item
items.sort()                 # Sort list
print("Items:", items)

# 2. Reference vs Copy
original = [[1, 2], [3, 4]]

# Reference (both point to same list)
ref = original
ref.append([5, 6])
print("After ref change, original:", original)

# Shallow Copy (outer list is copied, inner list is shared)
shallow = original.copy()
shallow[0][0] = 99
print("After shallow change, original:", original)

# Deep Copy (completely separate copy)
deep = copy.deepcopy(original)
deep[0][0] = 1
print("After deep change, original:", original)
print("Deep copy:", deep)
