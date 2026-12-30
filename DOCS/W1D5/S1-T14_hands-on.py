def add(a,b)-> float:
    """
    add two numbers
    """
    return a+b

print(add(1,2), add.__doc__)


#global counter
def increment_global():
    global counter
    counter += 1

#local count
def make_counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step


counter = 0
c1 = make_counter()
c2 = make_counter()
print(c1(), c1(), c2())



squares=[x**2 for x in range(1,11)]
print(squares)



lines = [{"sku": "SKU-001", "qty": 2}, {"sku": "SKU-002", "qty": 1}]
sku_list = [line["sku"] for line in lines]

print(sku_list)