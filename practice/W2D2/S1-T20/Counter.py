from collections import Counter
from Lib.collections import Counter


text = "hello python"
text = text.replace(" ", "")

result = Counter(text)
print(result)