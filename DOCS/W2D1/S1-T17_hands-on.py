def copy_vs_reference():
    list1 = [1, 2, [30, 40]]
    list2 = list1.copy()  # Shallow copy
    list3 = list1[:]  # Slice creates a shallow copy
    list4 = list(list1)  # Constructor creates a shallow copy

    list2.append(50)
    list2[2].append(99)
    print(list2, id(list2))
    print(list1, id(list1))
    print(list3, id(list3))
    print(list4, id(list4))
    list5=list4
    print(list5,id(list5))    
    

copy_vs_reference()

pod_a = {"101", "102", "103", "104"}
pod_b = {"103", "104", "105", "106"}

common = pod_a & pod_b              # Intersection
all_students = pod_a | pod_b        # Union
only_in_a = pod_a - pod_b           # Difference

print(f"Common to both pods: {common}")
print(f"All unique students: {all_students}")
print(f"Only in Pod A: {only_in_a}")



class inventorymngment:
    def __init__(self):
        self.inventory = {}

    def add_item(self, sku: str, name: str, qty: int, price: float):
        self.inventory[sku] = {"name": name, "qty": qty, "price": price}
        print(f"Added: {sku} - {name}")

    def search_item(self, sku: str):
        item = self.inventory.get(sku)
        if item:
            print(f"Found {sku}: {item}")
        else:
            print(f"Item {sku} not found")
        return item

    def update_quantity(self, sku: str, delta_qty: int):
        if sku in self.inventory:
            self.inventory[sku]["qty"] += delta_qty
            print(f"Updated {sku} quantity to {self.inventory[sku]['qty']}")
        else:
            print(f"Item {sku} not found for update")

    def delete_item(self, sku: str):
        removed = self.inventory.pop(sku, None)
        if removed:
            print(f"Deleted {sku}")
        else:
            print(f"Item {sku} not found for deletion")

if __name__ == "__main__":

    print("\n--- 3. Inventory Manager Test ---")
    im = inventorymngment()
    im.add_item("SKU-001", "Cotton T-Shirt", 50, 1180.00)
    im.add_item("SKU-002", "Basmati Rice 1kg", 100, 149.00)
    im.search_item("SKU-001")
    im.update_quantity("SKU-001", -2)  # Sold 2
    im.delete_item("SKU-002")
    print(im.inventory)