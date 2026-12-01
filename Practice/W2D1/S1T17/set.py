cat << 'EOF' > Practice/W2D1/S1T17/set_operations.py
batch_a = ["S101", "S102", "S103", "S102"]
batch_b = ["S103", "S104", "S105", "S104"]

# Convert lists to sets (removes duplicates)
set_a = set(batch_a)
set_b = set(batch_b)

print("Batch A:", set_a)
print("Batch B:", set_b)
print("Union (All):         ", set_a | set_b)
print("Intersection (Both): ", set_a & set_b)
print("Only in Batch A:     ", set_a - set_b)
print("Only in Batch B:     ", set_b - set_a)

