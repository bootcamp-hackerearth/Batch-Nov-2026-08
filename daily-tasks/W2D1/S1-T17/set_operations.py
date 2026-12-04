# Two student groups
group_a = ["ST101", "ST102", "ST103", "ST104"]
group_b = ["ST103", "ST104", "ST105", "ST106"]

# Convert lists into sets
set_a = set(group_a)
set_b = set(group_b)

print("Group A:", set_a)
print("Group B:", set_b)

# 1. Union - all unique student IDs
print("\nUnion:")
print(set_a.union(set_b))

# 2. Intersection - common student IDs
print("\nIntersection:")
print(set_a.intersection(set_b))

# 3. Difference - students only in Group A
print("\nDifference (A - B):")
print(set_a.difference(set_b))

# 4. Difference - students only in Group B
print("\nDifference (B - A):")
print(set_b.difference(set_a))

# 5. Symmetric difference - students in either group,
# but not in both
print("\nSymmetric Difference:")
print(set_a.symmetric_difference(set_b))

# 6. Check membership
print("\nMembership:")
print("ST101 in Group A:", "ST101" in set_a)
print("ST105 in Group A:", "ST105" in set_a)
