# Money is stored and computed in paise (integers) and shown with 2 decimals (R-06).


def is_paise(value):
    """True if value is a whole number of paise."""
    return isinstance(value, int) and not isinstance(value, bool)


def format_paise(paise):
    """Show paise as rupees with 2 decimals: 118000 -> '1180.00'."""
    sign = "-" if paise < 0 else ""
    rupees, rest = divmod(abs(paise), 100)
    return f"{sign}{rupees}.{rest:02d}"