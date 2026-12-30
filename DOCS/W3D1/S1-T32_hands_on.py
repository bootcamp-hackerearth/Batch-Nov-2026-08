class Employee:
    def __init__(self, name, base_salary):
        self.name=name
        self.base_salary=base_salary

    def calculate_salary(self):
        return self.base_salary

class Manager(Employee):
    def __init__(self, name, base_salary, bonus=10000):
        super().__init__(name,base_salary)
        self.bonus=bonus

    def calculate_salary(self):
        return self.base_salary + self.bonus



class Remotework():
    def workmode(self):
        return "Remote"



class ABEL(Manager, Remotework):
    pass


def main():
    worker=ABEL("Abel",50000)
    print(worker.calculate_salary())
    print(worker.workmode())


main()