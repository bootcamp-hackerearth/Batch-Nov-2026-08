
class Book:
    count = 0

    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year
        Book.count += 1

    def display(self):
        print("Title:", self.title)
        print("Author:", self.author)
        print("Year:", self.year)

    @classmethod
    def create_book(cls, data):
        title, author, year = data.split(",")
        return cls(title, author, int(year))

    @staticmethod
    def check_year(year):
        if year > 0 and year <= 2026:
            return True
        else:
            return False


book1 = Book("Python Basics", "John", 2022)
book2 = Book("Java Basics", "David", 2023)
book3 = Book.create_book("C Programming,Alex,2021")

book1.display()
book2.display()
book3.display()

print("Total books:", Book.count)
print("Valid year:", Book.check_year(2021))
