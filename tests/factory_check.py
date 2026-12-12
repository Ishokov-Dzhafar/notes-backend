def check(case, expected, actual):
    """Factory check: report the case, expected and actual values on mismatch."""
    if expected != actual:
        raise AssertionError({"case": case, "expected": expected, "actual": actual})
