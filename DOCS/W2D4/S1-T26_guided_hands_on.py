from pip._vendor.rich.align import AlignMethod
from multiprocessing.sharedctypes import Value
from datetime import date
class Book:
    total_books=0
    
    def __init__(self,title, author: str, year : int):
        if not self.isvalidyear(year):
            raise ValueError("year not valid")

        self.title=title
        self.author=author
        self.year=year
        Book.total_books +=1



    @staticmethod
    def isvalidyear(year:int)->bool:
        return 1500<=int(year)<=int(date.today().year)

    @classmethod
    def from_string(cls, text: str)-> Book:
        t, a, y=text.strip().split(',')
        return cls(t,a,y)

    def __str__(self):
        return f"title : {self.title}\n author : {self.author}\n year : {self.year}"
    

class BankAccount:
    def __init__(self, name, balance: float)-> BankAccount:
        self.name=name
        self.balance=balance
        self.history=[]

    def deposit(self,amount):
        self.balance+=amount
        self.history.append({f"deposit: {amount}"})
    def withdraw(self, amount):
        if self.balance>=amount:
            self.balance-=amount
            self.history.append({f"withdraw: {amount}"})
        else:
            raise ValueError("Balance low")
    def __str__(self):
        return f"Holder: {self.name}, Balance : {self.balance}\nHistory:{self.history}"
    
if __name__=='__main__':
    book1=Book("self control", "abel", 2021)
    print(book1)
    print(Book.from_string("deep work,cal, 2016"))


    acc1=BankAccount("abel", 10000)
    acc1.deposit(200)
    acc1.withdraw(14000)
    print(acc1)

    

