def calculate_total(amount, tax):
    total = amount + tax
    return total


def main():
    amount = float(input("Enter amount: "))
    tax = float(input("Enter tax: "))

    total = calculate_total(amount, tax)

    print("Total amount:", total)


if __name__ == "__main__":
    main()