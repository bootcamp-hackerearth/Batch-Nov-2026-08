class Book:

    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year

    def display(self):
        print("Title:", self.title)
        print("Author:", self.author)
        print("Year:", self.year)


b1 = Book("Python Basics", "John", 2022)
b2 = Book("Java Programming", "David", 2023)

b1.display()
b2.display()