def validate_positive_integer(value: int) -> bool:
    return isinstance(value, int) and value >= 0