products = ["Rice", "Milk", "Bread"]

print("Original products:", products)

# Add an item
products.append("Sugar")
print("After append:", products)

# Insert an item
products.insert(1, "Oil")
print("After insert:", products)

# Remove an item
products.remove("Milk")
print("After remove:", products)

# Remove the last item
removed_item = products.pop()
print("Removed item:", removed_item)
print("After pop:", products)

# Sort the list
products.sort()
print("Sorted products:", products)


# 2. Copy vs Reference

print("\n--- Reference Example ---")

original = ["Rice", "Milk", "Bread"]

reference = original

reference.append("Sugar")

print("Original list:", original)
print("Reference list:", reference)

# Both variables point to the same list.


print("\n--- Copy Example ---")

original_items = ["Rice", "Milk", "Bread"]

copied_items = original_items.copy()

copied_items.append("Sugar")

print("Original list:", original_items)
print("Copied list:", copied_items)

# Changes to the copied list do not affect the original list.
