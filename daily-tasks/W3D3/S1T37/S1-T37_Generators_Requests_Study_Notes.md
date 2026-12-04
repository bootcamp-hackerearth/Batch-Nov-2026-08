import pypandoc

content = """# S1-T37 – Generators & the Requests Library

## 1. Python Generators

A **generator** is a special type of Python function that produces values one at a time instead of storing all values in memory. Generators are useful when working with large amounts of data because they are memory-efficient.

### Key concepts

- `yield`: Produces a value and pauses the function's execution. The function continues from where it paused when the next value is requested.
- `next()`: Retrieves the next value from a generator.
- `iter()`: Creates an iterator from an iterable object.
- Generators produce values lazily, only when they are needed.

### Example

```python
def my_generator():
    yield 10
    yield 20
    yield 30

gen = my_generator()

print(next(gen))
print(next(gen))
print(next(gen))
```

**Output:**

```text
10
20
30
```

## 2. Fibonacci Generator

The **Fibonacci sequence** is a series of numbers in which each number is the sum of the two previous numbers.

Example: `0, 1, 1, 2, 3, 5, 8, 13, ...`

A generator can produce Fibonacci numbers one at a time without creating the entire sequence in memory.

### Example

```python
def fibonacci():
    a, b = 0, 1

    while True:
        yield a
        a, b = b, a + b
```

This generator is infinite. Use a tool such as `islice()` to take only the number of values required.

## 3. Using `islice()`

`islice()` is available in Python's `itertools` module. It retrieves a specified number or range of values from an iterator or generator.

### Example

```python
from itertools import islice

numbers = (x for x in range(100))

for num in islice(numbers, 5):
    print(num)
```

**Output:**

```text
0
1
2
3
4
```

### Fibonacci with `islice()`

```python
from itertools import islice

def fibonacci():
    a, b = 0, 1

    while True:
        yield a
        a, b = b, a + b

for number in islice(fibonacci(), 10):
    print(number, end=" ")
```

**Output:**

```text
0 1 1 2 3 5 8 13 21 34
```

## 4. Reading a Large File with a Generator

When a large file is read using `file.read()` or `readlines()`, its contents may be loaded into memory at once. Reading the file line by line with a generator is more memory-efficient.

### Example

```python
def read_file(filename):
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            yield line.strip()

for line in read_file("sample.txt"):
    print(line)
```

**Key points:**

- The file is processed one line at a time.
- `yield` returns each line without collecting all lines in a list.
- `with open()` automatically closes the file after processing.
- This approach is useful for large log files, datasets, and text files.

## 5. Python Requests Library

The **Requests** library is a popular Python library used to send HTTP requests and communicate with web servers and APIs.

Install it using:

```bash
python -m pip install requests
```

Import it in a Python program:

```python
import requests
```

### Common HTTP methods

| Method | Purpose |
|---|---|
| `requests.get()` | Retrieves data from a server |
| `requests.post()` | Sends data to a server |
| `requests.put()` | Updates or replaces data |
| `requests.patch()` | Partially updates data |
| `requests.delete()` | Deletes data |

### Important response attributes and methods

| Attribute / Method | Purpose |
|---|---|
| `response.status_code` | Returns the HTTP status code |
| `response.json()` | Converts a JSON response into Python data |
| `response.text` | Returns the response body as text |
| `response.raise_for_status()` | Raises an HTTP error for unsuccessful status codes |
| `response.headers` | Provides response headers |

### Example: Calling a public JSON API

JSONPlaceholder is a free public testing API.

```python
import requests

url = "https://jsonplaceholder.typicode.com/posts/1"

response = requests.get(url, timeout=10)
response.raise_for_status()

data = response.json()

print("Post ID:", data["id"])
print("User ID:", data["userId"])
print("Title:", data["title"])
print("Body:", data["body"])
```

## 6. Error Handling in Requests

API calls may fail because of network problems, timeouts, unsuccessful HTTP responses, or invalid response data. Use `try` and `except` to handle these errors safely.

### Common Requests exceptions

| Exception | Meaning |
|---|---|
| `requests.exceptions.Timeout` | The request took too long |
| `requests.exceptions.ConnectionError` | A connection to the server could not be established |
| `requests.exceptions.HTTPError` | The server returned an unsuccessful HTTP status code when `raise_for_status()` was called |
| `requests.exceptions.RequestException` | Base exception for Requests-related errors |

### Example

```python
import requests

try:
    response = requests.get(
        "https://jsonplaceholder.typicode.com/posts/1",
        timeout=10
    )
    response.raise_for_status()

    data = response.json()
    print("Title:", data["title"])

except requests.exceptions.Timeout:
    print("Error: Request timed out.")

except requests.exceptions.ConnectionError:
    print("Error: Unable to connect to the API.")

except requests.exceptions.HTTPError as error:
    print("HTTP Error:", error)

except requests.exceptions.RequestException as error:
    print("Request Error:", error)

except ValueError:
    print("Error: Invalid JSON response.")
```

## 7. Key Takeaways

- Generators use `yield` to produce values one at a time.
- Generators are memory-efficient and useful for large or continuous data.
- Fibonacci generators can produce a sequence without storing it completely.
- `itertools.islice()` helps retrieve a limited number of values from a generator.
- Generators can read large files line by line.
- The Requests library is used to communicate with APIs and web services.
- `requests.get()` retrieves data, and `response.json()` parses JSON responses.
- `response.raise_for_status()` and exception handling help manage API errors.

## 8. Preparation for Hands-on Work (S1-T38)

The following concepts will be applied in the hands-on exercises:

1. Write a generator that yields even numbers.
2. Write a Fibonacci generator and retrieve values using `islice()`.
3. Read a large file line by line using a generator.
4. Call a public JSON API using Requests, print selected fields, and handle errors.
"""

output_path = "/mnt/data/S1-T37_Generators_Requests_Study_Notes.md"
pypandoc.convert_text(content, "md", format="md", outputfile=output_path, extra_args=["--standalone"])
print(f"Created: {output_path}")
