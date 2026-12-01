
# S1-T34 – Dunder (Magic) Methods
## W3D2 – Foundation / Learning Task

### 1. What are Dunder Methods?

Dunder means Double Underscore.

Dunder methods are special methods in Python that begin and end with double underscores.

Examples:
- `__init__()`
- `__str__()`
- `__repr__()`
- `__len__()`
- `__eq__()`
- `__add__()`

Python automatically calls these methods when we use certain built-in operations.

### 2. Why are Dunder Methods Used?

- To define how objects behave with built-in Python operations.
- To make custom classes easier to use.
- To support operators such as `+`, `-`, and `==`.
- To control how objects are displayed.
- To make custom objects iterable and comparable.

### 3. Important Dunder Methods

| Method | Purpose | Example |
|---|---|---|
| `__init__()` | Initializes an object | `Money(100)` |
| `__str__()` | Returns a readable string | `print(obj)` |
| `__repr__()` | Returns a developer-friendly representation | `repr(obj)` |
| `__eq__()` | Defines equality comparison | `obj1 == obj2` |
| `__lt__()` | Defines less-than comparison | `obj1 < obj2` |
| `__add__()` | Defines addition | `obj1 + obj2` |
| `__sub__()` | Defines subtraction | `obj1 - obj2` |
| `__mul__()` | Defines multiplication | `obj * 2` |
| `__len__()` | Returns the length | `len(obj)` |
| `__iter__()` | Makes an object iterable | `for item in obj` |
| `__contains__()` | Defines membership checking | `item in obj` |

### 4. String Representation

**`__str__()`**
- Provides a user-friendly representation.
- Called by `print()` and `str()`.

**`__repr__()`**
- Provides a developer-friendly representation.
- Called by `repr()`.
- Also used when displaying objects inside lists and other containers.

Example:

```python
class Student:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return f"Student name: {self.name}"

    def __repr__(self):
        return f"Student({self.name!r})"


student = Student("Arun")

print(student)
print(repr(student))
```

### 5. Operator Overloading

Operator overloading means defining how operators behave with custom objects.

Examples:

- `__eq__()` – equality (`==`)
- `__lt__()` – less than (`<`)
- `__add__()` – addition (`+`)
- `__sub__()` – subtraction (`-`)
- `__mul__()` – multiplication (`*`)

Example:

```python
class Number:
    def __init__(self, value):
        self.value = value

    def __add__(self, other):
        return Number(self.value + other.value)


a = Number(10)
b = Number(20)

result = a + b
print(result.value)
```

Output:

```text
30
```

### 6. Iteration and Membership

**`__len__()`**
- Defines the behavior of `len(object)`.

**`__iter__()`**
- Returns an iterator.
- Allows an object to be used in a `for` loop.

**`__contains__()`**
- Defines the behavior of the `in` operator.

Example:

```python
class Playlist:
    def __init__(self, songs):
        self.songs = songs

    def __len__(self):
        return len(self.songs)

    def __iter__(self):
        return iter(self.songs)

    def __contains__(self, song):
        return song in self.songs


playlist = Playlist(["Song A", "Song B"])

print(len(playlist))
print("Song A" in playlist)

for song in playlist:
    print(song)
```

### 7. Real-Time Applications

- Money classes use operator overloading for calculations.
- Vector classes use `+`, `-`, and `*`.
- Playlist classes use iteration and membership checking.
- Product classes use comparison methods for sorting.
- Custom objects use `__str__()` and `__repr__()` for readable output.

### 8. Key Takeaways

- Dunder methods customize the behavior of Python objects.
- Python automatically invokes them for supported operations.
- Operator overloading makes custom objects behave like built-in types.
- `__str__()` and `__repr__()` control object representation.
- `__iter__()` and `__contains__()` support iteration and membership.
