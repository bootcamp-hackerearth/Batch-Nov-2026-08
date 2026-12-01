str_id = "S001"
str_till = "T01"

int_max_txns = 5000
int_discount_limit = 10

int_price_paise = 118000
int_quantity = 2
bool_offline = True

total_paise = int_price_paise * int_quantity

print("Store:", str_id)
print("Till:", str_till)
print("Total:", total_paise)
print("Offline:", bool_offline)