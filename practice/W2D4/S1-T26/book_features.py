class Book:

    book_count = 0

    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year

        Book.book_count += 1

    @classmethod
    def from_string(cls, data):
        title, author, year = data.split(",")
        return cls(title, author, int(year))

    @staticmethod
    def validate_year(year):
        return 0 < year <= 2026

    def display(self):
        print(self.title, self.author, self.year)


b1 = Book("Python", "John", 2022)
b2 = Book("Java", "David", 2023)

b3 = Book.from_string("C Programming,James,2020")

b1.display()
b2.display()
b3.display()

print("Total books:", Book.book_count)

print(Book.validate_year(2024))