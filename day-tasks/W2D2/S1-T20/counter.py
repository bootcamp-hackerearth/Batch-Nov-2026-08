
from collections import Counter

# Input text
text = "python programming"

# Count each character
character_count = Counter(text)

# Display character counts
print("Character Frequency:")

for character, count in character_count.items():
    if character == " ":
        print("Space:", count)
    else:
        print(character, ":", count)

# Display the 3 most common characters
print("\nTop 3 Characters:")
print(character_count.most_common(3))
