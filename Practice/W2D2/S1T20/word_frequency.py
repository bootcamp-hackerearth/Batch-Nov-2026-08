
from collections import Counter
import re

with open("sample.txt", "r") as file:
    text = file.read().lower()

words = re.findall(r"\b[a-z]+\b", text)

word_count = Counter(words)

print("Top 10 Most Frequent Words:")

for word, count in word_count.most_common(10):
    print(word, ":", count)
