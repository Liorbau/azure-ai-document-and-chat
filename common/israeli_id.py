"""The Israeli ID check digit rule, shared by the form validation and the chatbot profile."""


def has_valid_check_digit(id_number: str) -> bool:
    """Weights 1,2,1,2... from the left. A two-digit product adds its digits."""
    total = 0
    for position, digit in enumerate(id_number):
        product = int(digit) * (1 + position % 2)
        total += product - 9 if product > 9 else product
    return total % 10 == 0
