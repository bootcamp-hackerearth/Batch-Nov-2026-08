
import json

data = {
    "id": 101,
    "amount": 500,
    "payment": "UPI"
}

# Save data
with open("transaction.json", "w") as file:
    json.dump(data, file)

print("Data saved successfully")

# Read data
with open("transaction.json", "r") as file:
    result = json.load(file)

print(result)
