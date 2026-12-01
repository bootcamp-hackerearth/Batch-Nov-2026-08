# W1D4 – Loops & String Handling (S1-T10)

## 1. Loops in Python

A loop is used to execute a block of code repeatedly.

### Types of Loops

**1. For Loop**
- Used to iterate over a sequence such as a list, string, or range.
- Executes once for each item in the sequence.

**2. While Loop**
- Repeats as long as the given condition is True.
- Stops when the condition becomes False.

### Loop Control Statements

- **break:** Exits the loop immediately.
- **continue:** Skips the current iteration and moves to the next iteration.
- **Nested Loop:** A loop inside another loop.

## 2. String Handling in Python

A string is a sequence of characters enclosed in single or double quotes.

### String Immutability
- Strings are immutable, meaning they cannot be modified directly after creation.
- String methods return a new string without changing the original string.

### Indexing
- Used to access individual characters in a string.
- s[0] – Accesses the first character.
- s[-1] – Accesses the last character.

### Slicing
- Used to extract a portion of a string.
- Syntax: s[start:end]

### Common String Methods

|    Method     |            Purpose                |
| strip()       | Removes whitespace from both ends |
| lower()       | Converts to lowercase             |
| upper()       | Converts to uppercase             |
| title()       | Converts to title case            |
| split(",")    | Converts a string into a list     |
| ",".join(lst) | Converts a list into a string     |
| replace(a, b) | Replaces one string with another  |

### F-Strings
- Used to insert variables into strings.
- Helps format output in a readable way.
- Example: `f"Total: {amt / 100:.2f}"`
- `.2f` displays the value with two decimal places.

## 3. Application in RET-CP-02 (POS Project)

**Loops:**
- Iterate through transaction line items.
- Calculate gross amount, discount, tax, and grand total.
- Process multiple products in a single sale.

**String Handling:**
- Clean product names and SKU inputs.
- Remove unwanted spaces from cashier inputs.
- Convert product codes into a standard format.
- Validate and process text inputs.

**F-Strings:**
- Display transaction totals.
- Format prices with two decimal places.



