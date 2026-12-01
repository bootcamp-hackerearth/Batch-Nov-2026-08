inventory = {}

def add_item(item_id, name, price, qty):
    inventory[item_id] = {"name": name, "price": price, "qty": qty}
    print(f"Added: {item_id} -> {inventory[item_id]}")

def search_item(item_id):
    item = inventory.get(item_id)
    print(f"Search {item_id}:", item if item else "Not found")

def update_item(item_id, price=None, qty=None):
    if item_id in inventory:
        if price is not None:
            inventory[item_id]["price"] = price
        if qty is not None:
            inventory[item_id]["qty"] = qty
        print(f"Updated {item_id}:", inventory[item_id])
    else:
        print(f"{item_id} not found")

def delete_item(item_id):
    removed = inventory.pop(item_id, None)
    print(f"Deleted {item_id}:", removed if removed else "Not found")

# Run Demo
add_item("P01", "Notebook", 50, 100)
add_item("P02", "Pen", 10, 200)
search_item("P01")
update_item("P01", price=55, qty=90)
delete_item("P02")
print("Final Inventory:", inventory)
