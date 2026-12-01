
# 1. Local Scope

def show_price():
    price = 100
    print("Local price:", price)

show_price()


# 2. Global Scope

count = 0

def update_count():
    global count
    count = count + 1

update_count()

print("Global count:", count)

