
class Book:
    def __init__(self, title, author, price):
        self.title = title
        self.author = author
        self.price = price

    def display_details(self):
        print("Book Title:", self.title)
        print("Author:", self.author)
        print("Price:", self.price)


# Create book objects
book1 = Book("Python Basics", "John", 450)
book2 = Book("Learning OOP", "David", 550)

# Display book details
book1.display_details()

print()

book2.display_details()
