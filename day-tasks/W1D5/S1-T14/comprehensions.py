
# 1. Create squares from 1 to 10
squares = [x ** 2 for x in range(1, 11)]
print("1. Squares:", squares)


# 2. Get even numbers from 1 to 20
even_numbers = [x for x in range(1, 21) if x % 2 == 0]
print("2. Even Numbers:", even_numbers)


# 3. Get odd numbers from 1 to 15
odd_numbers = [x for x in range(1, 16) if x % 2 != 0]
print("3. Odd Numbers:", odd_numbers)


# 4. Convert names to uppercase
names = ["alice", "bob", "john"]
uppercase_names = [name.upper() for name in names]
print("4. Uppercase Names:", uppercase_names)


# 5. Get words longer than 4 characters
words = ["cat", "apple", "orange", "dog"]
long_words = [word for word in words if len(word) > 4]
print("5. Long Words:", long_words)


# 6. Find the length of each word
word_lengths = [len(word) for word in words]
print("6. Word Lengths:", word_lengths)


# 7. Remove duplicate numbers using set comprehension
numbers = [1, 2, 2, 3, 3, 3]
unique_numbers = {x for x in numbers}
print("7. Unique Numbers:", unique_numbers)


# 8. Create a dictionary of numbers and their squares
square_dict = {x: x ** 2 for x in range(1, 6)}
print("8. Square Dictionary:", square_dict)


# 9. Extract positive numbers
values = [-10, 10, -20, 20, 30]
positive_numbers = [x for x in values if x > 0]
print("9. Positive Numbers:", positive_numbers)


# 10. Flatten a nested list
nested = [[1, 2], [3, 4]]
flattened = [item for sublist in nested for item in sublist]
print("10. Flattened List:", flattened)
