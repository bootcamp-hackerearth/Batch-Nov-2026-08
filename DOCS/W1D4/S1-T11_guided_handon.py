import random
def mult_table(n=5):
    for i in range(1, n+1):
        row = ""
        for j in range(1, n+1):
            row += str(i*j).rjust(4)
        print(row)

def guess_game():
    print("\n--- Guess the Number ---")
    secret = random.randint(1, 20)
    tries = 0
    print("pick a number 1-20")
    while True:
        try:
            g = int(input("> "))
        except:
            print("thats not a number, try again")
            continue
        tries += 1
        if g == secret:
            print("yep! got it in", tries, "tries")
            break
        elif g < secret:
            print("too low")
        else:
            print("too high")
def is_pal(s):
    s = s.lower().replace(" ", "")
    return s == s[::-1]

def word_count(s):
    return len(s.split())

def title_case(s):
    words = s.split()
    out = []
    for w in words:
        out.append(w[0].upper() + w[1:])
    return " ".join(out)

def show_prices():
    items = [
        ("001", "T-Shirt", 1180.00),
        ("002", "Rice 1kg", 149.00),
        ("003", "Honey 500g", 399.50),
        ("004", "Coffee", 275.00),
    ]
    for sku, name, price in items:
        print(sku, name, "Rs.", price)

mult_table(5)
print("palindrome:", is_pal("racecar"))
print("word count:", word_count("POS and in store"))
print("title case:", title_case("point of sale"))
show_prices()   