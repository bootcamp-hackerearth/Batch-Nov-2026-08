
class Book:
    # Class attribute
    book_count = 0

    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year

        # Increase count whenever a book is created
        Book.book_count += 1

    # Class method: alternative constructor
    @classmethod
    def from_string(cls, book_data):
        title, author, year = book_data.split(",")
        return cls(title, author, int(year))

    # Static method: validate publication year
    @staticmethod
    def is_valid_year(year):
        return 0 < year <= 2026

    def display_details(self):
        print("Title:", self.title)
        print("Author:", self.author)
        print("Year:", self.year)


# Create objects normally
book1 = Book("Python Basics", "John", 2020)
book2 = Book("Learning OOP", "David", 2022)

# Create an object using class method
book3 = Book.from_string("Advanced Python,Smith,2024")

# Display details
book1.display_details()
print()

book3.display_details()

# Display class attribute
print("\nTotal books:", Book.book_count)

# Test static method
print("Valid year:", Book.is_valid_year(2024))
print("Invalid year:", Book.is_valid_year(0))
