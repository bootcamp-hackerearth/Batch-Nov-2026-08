# Functions
print("Functions : ")
def calculate_total(price, quantity):
    return price * quantity

print(calculate_total(100, 2))
print()

# Scope
print("Scope : ")
store = "Chennai Store"  # Global variable

def display():
    price = 100  # Local variable
    print(store)
    print(price)

display()
print()

#Comprehensions
print("List Comprehensions : ")
prices = [100, 200, 300, 400]

high_prices = [price for price in prices if price >= 300]

print(high_prices)
print()