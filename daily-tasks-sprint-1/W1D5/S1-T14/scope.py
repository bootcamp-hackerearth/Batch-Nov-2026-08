
# Global variable
total = 100


def local_scope():
    """Demonstrate a local variable."""
    message = "This is a local variable"
    print(message)


def global_scope():
    """Demonstrate modifying a global variable."""
    global total
    total += 50
    print("Updated global total:", total)


def nonlocal_scope():
    """Demonstrate modifying an enclosing function variable."""
    count = 0

    def inner_function():
        nonlocal count
        count += 1
        print("Inside inner function:", count)

    inner_function()
    inner_function()

    print("Final nonlocal count:", count)


def main():
    """Run all scope demonstrations."""
    print("----- Local Scope -----")
    local_scope()

    print("\n----- Global Scope -----")
    print("Before update:", total)
    global_scope()

    print("\n----- Nonlocal Scope -----")
    nonlocal_scope()


if __name__ == "__main__":
    main()
