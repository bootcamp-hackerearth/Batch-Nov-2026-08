
from collections import namedtuple

# Create a namedtuple for cashier records
Cashier = namedtuple("Cashier", ["name", "total_sales"])

# Store cashier sales records
cashiers = [
    Cashier("Arun", 25000),
    Cashier("Bala", 18000),
    Cashier("Priya", 32000),
    Cashier("Kumar", 22000),
    Cashier("Divya", 28000),
]

# Sort cashiers by total sales in descending order
leaderboard = sorted(
    cashiers,
    key=lambda cashier: cashier.total_sales,
    reverse=True
)

# Display leaderboard
print("CASHIER SALES LEADERBOARD")
print("-------------------------")

for rank, cashier in enumerate(leaderboard, start=1):
    print(
        f"{rank}. {cashier.name} - "
        f"Rs. {cashier.total_sales}"
    )
