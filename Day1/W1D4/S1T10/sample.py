# POS Transaction Example

products = [" milk ", " RICE ", " bread "]
prices = [10000, 20000, 30000]

gross = 0

for i in range(len(products)):
    product_name = products[i].strip().title()
    amount = prices[i]

    gross += amount

    print(f"{product_name}: ₹{amount / 100:.2f}")

print("--------------------")
print(f"Gross Total: ₹{gross / 100:.2f}")