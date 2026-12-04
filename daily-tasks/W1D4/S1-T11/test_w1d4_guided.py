from loops_and_strings import (
    count_words,
    format_price_table,
    is_palindrome,
    play_guessing_game,
    to_title_case,
)


def test_guessing_game_attempt_count():
    assert play_guessing_game(secret=14, simulated_guesses=[6, 18, 14]) == 3


def test_string_utilities():
    assert is_palindrome("Racecar") is True
    assert is_palindrome("Never odd or even") is True
    assert is_palindrome("Python") is False
    assert count_words("  fast in-store checkout  ") == 3
    assert to_title_case("retail pos system") == "Retail Pos System"


def test_format_price_table():
    output = format_price_table([("SKU-101", "Cotton Shirt", 18, 1180.00)])
    assert "SKU-101" in output
    assert "Cotton Shirt" in output
    assert "1180.00" in output
