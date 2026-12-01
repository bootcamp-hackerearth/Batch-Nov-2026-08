
# S1-T17 - Task 3
# Inventory Manager using Lists and Dictionaries

inventory = [
    {
        "sku_id": "P101",
        "name": "Rice",
        "quantity": 50,
        "price": 60.0
    },
    {
        "sku_id": "P102",
        "name": "Milk",
        "quantity": 30,
        "price": 25.0
    },
    {
        "sku_id": "P103",
        "name": "Bread",
        "quantity": 20,
        "price": 35.0
    }
]


def display_inventory():
    """Display all products in inventory."""
    print("\n--- Inventory List ---")

    if not inventory:
        print("Inventory is empty.")
        return

    for product in inventory:
        print(
            f"SKU: {product['sku_id']} | "
            f"Name: {product['name']} | "
            f"Quantity: {product['quantity']} | "
            f"Price: Rs.{product['price']:.2f}"
        )


def add_product():
    """Add a new product to inventory."""
    sku_id = input("Enter SKU ID: ").strip()

    if search_product_by_id(sku_id) is not None:
        print("Product with this SKU already exists.")
        return

    name = input("Enter product name: ").strip()

    if not name:
        print("Product name cannot be empty.")
        return

    try:
        quantity = int(input("Enter quantity: "))
        price = float(input("Enter price: "))

        if quantity < 0 or price < 0:
            print("Quantity and price cannot be negative.")
            return

    except ValueError:
        print("Please enter valid numeric values.")
        return

    product = {
        "sku_id": sku_id,
        "name": name,
        "quantity": quantity,
        "price": price
    }

    inventory.append(product)
    print("Product added successfully.")


def search_product_by_id(sku_id):
    """Find a product using its SKU ID."""
    for product in inventory:
        if product["sku_id"].lower() == sku_id.lower():
            return product

    return None


def search_product():
    """Search and display a product."""
    sku_id = input("Enter SKU ID to search: ").strip()

    product = search_product_by_id(sku_id)

    if product is None:
        print("Product not found.")
    else:
        print("\nProduct found:")
        print(product)


def update_product():
    """Update quantity and price of an existing product."""
    sku_id = input("Enter SKU ID to update: ").strip()

    product = search_product_by_id(sku_id)

    if product is None:
        print("Product not found.")
        return

    try:
        quantity = int(input("Enter new quantity: "))
        price = float(input("Enter new price: "))

        if quantity < 0 or price < 0:
            print("Quantity and price cannot be negative.")
            return

    except ValueError:
        print("Please enter valid numeric values.")
        return

    product["quantity"] = quantity
    product["price"] = price

    print("Product updated successfully.")


def delete_product():
    """Delete a product using its SKU ID."""
    sku_id = input("Enter SKU ID to delete: ").strip()

    product = search_product_by_id(sku_id)

    if product is None:
        print("Product not found.")
        return

    inventory.remove(product)
    print("Product deleted successfully.")


def main():
    """Run the inventory manager menu."""
    while True:
        print("\n===== INVENTORY MANAGER =====")
        print("1. Display Inventory")
        print("2. Add Product")
        print("3. Search Product")
        print("4. Update Product")
        print("5. Delete Product")
        print("6. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            display_inventory()

        elif choice == "2":
            add_product()

        elif choice == "3":
            search_product()

        elif choice == "4":
            update_product()

        elif choice == "5":
            delete_product()

        elif choice == "6":
            print("Exiting Inventory Manager.")
            break

        else:
            print("Invalid choice. Please select 1 to 6.")


if __name__ == "__main__":
    main()
