
# def format_money(amount_paise: int) -> str:
#     if isinstance(amount_paise, bool) or not isinstance(amount_paise, int):
#         raise ValueError("Money amount must be an integer in paise")

#     rupees = amount_paise // 100
#     paise = amount_paise % 100

#     return f"{rupees}.{paise:02d}"

def format_money(amount_paise: int) -> str:
    if isinstance(amount_paise, bool) or not isinstance(amount_paise, int):
        raise ValueError("Money amount must be an integer in paise")

    sign = "-" if amount_paise < 0 else ""
    amount = abs(amount_paise)

    rupees = amount // 100
    paise = amount % 100

    return f"{sign}{rupees}.{paise:02d}"
