from collections import Counter
import re

# Read text from the file
file_path = "day-tasks/W2D2/S1-T20/sample_text.txt"

with open(file_path, "r", encoding="utf-8") as file:
    text = file.read()

# Convert text to lowercase
text = text.lower()

# Extract words and ignore punctuation
words = re.findall(r"\b[a-z]+\b", text)

# Count word frequencies
word_count = Counter(words)

# Display total number of words
print("Total words:", len(words))

# Display top 10 frequently used words
print("\nTop 10 Most Frequent Words:")

for word, count in word_count.most_common(10):
    print(f"{word}: {count}")
