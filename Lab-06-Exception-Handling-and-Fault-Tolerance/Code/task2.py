"""TASK 2 - Safe mathematical operations library (14 operations).

Every function returns either the numeric result or an "Error: ..." string.
"""
import math
import sys


def _check_numbers(*args):
    for a in args:
        if isinstance(a, bool) or not isinstance(a, (int, float)):
            raise TypeError
    return True


def _check_result(result, *operands):
    """Detect overflow (inf) and underflow (non-zero inputs -> 0.0)."""
    if isinstance(result, float):
        if math.isinf(result):
            raise OverflowError
        if math.isnan(result):
            raise ValueError
        if result == 0.0 and all(o != 0 for o in operands):
            raise ArithmeticError("underflow")
    return result


def _safe(func):
    """Decorator that converts exceptions into friendly error strings."""
    def wrapper(*args, **kwargs):
        try:
            _check_numbers(*args)
            return func(*args, **kwargs)
        except TypeError:
            return "Error: Invalid operand type (numbers required)"
        except ZeroDivisionError:
            return "Error: Cannot divide by zero"
        except OverflowError:
            return "Error: Result too large (overflow)"
        except ArithmeticError as e:
            if "underflow" in str(e):
                return "Error: Result too small (underflow)"
            return f"Error: Arithmetic problem ({e})"
        except ValueError as e:
            return f"Error: {e}" if str(e) else "Error: Invalid operation"
        except Exception as e:  # last line of defence
            return f"Error: Unexpected problem ({e})"
    wrapper.__name__ = func.__name__
    wrapper.__doc__ = func.__doc__
    return wrapper


@_safe
def safe_add(a, b):
    result = a + b
    if isinstance(result, float) and math.isinf(result):
        raise OverflowError
    return result


@_safe
def safe_subtract(a, b):
    return a - b


@_safe
def safe_multiply(a, b):
    return _check_result(a * b, a, b)


@_safe
def safe_divide(a, b):
    if b == 0:
        raise ZeroDivisionError
    return _check_result(a / b, a, b)


@_safe
def safe_floor_divide(a, b):
    if b == 0:
        raise ZeroDivisionError
    return a // b


@_safe
def safe_modulo(a, b):
    if b == 0:
        raise ZeroDivisionError
    return a % b


@_safe
def safe_power(a, b):
    if a == 0 and b < 0:
        raise ZeroDivisionError
    result = a ** b
    if isinstance(result, complex):
        raise ValueError("Cannot raise negative number to a fractional power")
    return _check_result(result, a, b)


@_safe
def safe_sqrt(a):
    if a < 0:
        raise ValueError("Cannot take square root of negative number")
    return math.sqrt(a)


@_safe
def safe_nth_root(a, n):
    if n == 0:
        raise ValueError("Root degree cannot be zero")
    if a < 0 and (not float(n).is_integer() or int(n) % 2 == 0):
        raise ValueError("Cannot take this root of a negative number")
    if a < 0:
        return -((-a) ** (1 / n))
    return a ** (1 / n)


@_safe
def safe_log(a, base=math.e):
    if a <= 0:
        raise ValueError("Logarithm undefined for zero or negative numbers")
    if base <= 0 or base == 1:
        raise ValueError("Invalid logarithm base")
    return math.log(a, base)


@_safe
def safe_factorial(n):
    if not float(n).is_integer():
        raise ValueError("Factorial requires an integer")
    if n < 0:
        raise ValueError("Factorial undefined for negative numbers")
    if n > 20000:
        raise OverflowError
    return math.factorial(int(n))


@_safe
def safe_percentage(part, whole):
    if whole == 0:
        raise ZeroDivisionError
    return (part / whole) * 100


@_safe
def safe_average(a, b):
    return (a + b) / 2


@_safe
def safe_abs(a):
    return abs(a)


@_safe
def safe_exp(a):
    return _check_result(math.exp(a), a) if a != 0 else 1.0


if __name__ == "__main__":
    tests = [
        ("safe_add(5, 3)", lambda: safe_add(5, 3)),
        ("safe_subtract(5, 8)", lambda: safe_subtract(5, 8)),
        ("safe_multiply(4, 2.5)", lambda: safe_multiply(4, 2.5)),
        ("safe_multiply(1e308, 10)", lambda: safe_multiply(1e308, 10)),
        ("safe_multiply(1e-200, 1e-200)", lambda: safe_multiply(1e-200, 1e-200)),
        ("safe_divide(10, 2)", lambda: safe_divide(10, 2)),
        ("safe_divide(10, 0)", lambda: safe_divide(10, 0)),
        ("safe_divide(10, 'a')", lambda: safe_divide(10, "a")),
        ("safe_floor_divide(7, 2)", lambda: safe_floor_divide(7, 2)),
        ("safe_floor_divide(7, 0)", lambda: safe_floor_divide(7, 0)),
        ("safe_modulo(7, 3)", lambda: safe_modulo(7, 3)),
        ("safe_modulo(7, 0)", lambda: safe_modulo(7, 0)),
        ("safe_power(2, 10)", lambda: safe_power(2, 10)),
        ("safe_power(10.0, 400)", lambda: safe_power(10.0, 400)),
        ("safe_power(0, -1)", lambda: safe_power(0, -1)),
        ("safe_power(-8, 0.5)", lambda: safe_power(-8, 0.5)),
        ("safe_sqrt(16)", lambda: safe_sqrt(16)),
        ("safe_sqrt(-4)", lambda: safe_sqrt(-4)),
        ("safe_nth_root(27, 3)", lambda: safe_nth_root(27, 3)),
        ("safe_nth_root(-16, 2)", lambda: safe_nth_root(-16, 2)),
        ("safe_log(100, 10)", lambda: safe_log(100, 10)),
        ("safe_log(-5)", lambda: safe_log(-5)),
        ("safe_factorial(5)", lambda: safe_factorial(5)),
        ("safe_factorial(-3)", lambda: safe_factorial(-3)),
        ("safe_percentage(45, 60)", lambda: safe_percentage(45, 60)),
        ("safe_percentage(5, 0)", lambda: safe_percentage(5, 0)),
        ("safe_average(10, 20)", lambda: safe_average(10, 20)),
        ("safe_abs(-9)", lambda: safe_abs(-9)),
        ("safe_abs(None)", lambda: safe_abs(None)),
        ("safe_exp(1000)", lambda: safe_exp(1000)),
    ]
    for label, fn in tests:
        print(f"{label:<34} -> {fn()}")
