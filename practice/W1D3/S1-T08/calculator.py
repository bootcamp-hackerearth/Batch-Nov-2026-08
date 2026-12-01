
def get_result(first_number, second_number, choice):

    if choice == "1":
        return first_number + second_number

    elif choice == "2":
        return first_number - second_number

    elif choice == "3":
        return first_number * second_number

    elif choice == "4":
        
        return first_number / second_number

    


def main():
    print("Welcome to My Calculator!")

    first_number = float(input("Enter first number: "))
    second_number = float(input("Enter second number: "))

    print("\n1. Add")
    print("2. Subtract")
    print("3. Multiply")
    print("4. Divide")

    choice = input("Select an operation: ")

    try:
        result = get_result(first_number, second_number, choice)
        print("Calculated Result:", result)
    except ZeroDivisionError:
        print("Cannot divide by zero!")



if __name__ == "__main__":
    main()

