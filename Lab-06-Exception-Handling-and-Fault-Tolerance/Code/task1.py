"""TASK 1 - Safely read a non-negative integer from the user (3 attempts)."""


class NegativeNumberError(ValueError):
    """Raised when the user enters a negative integer."""


def _parse_non_negative_int(text):
    text = text.strip()
    if text == "":
        raise ValueError("Input cannot be empty.")
    try:
        value = int(text)
    except ValueError:
        raise ValueError(f"'{text}' is not a valid integer (strings/decimals are rejected).") from None
    if value < 0:
        raise NegativeNumberError(f"{value} is negative. Please enter a number >= 0.")
    return value


def safe_read_int(prompt="Enter a non-negative integer: ", retries=3, input_func=input):
    """Return a valid non-negative int, or None after `retries` failed attempts."""
    for attempt in range(1, retries + 1):
        try:
            raw = input_func(prompt)
            value = _parse_non_negative_int(raw)
        except NegativeNumberError as e:
            print(f"[Attempt {attempt}/{retries}] Negative number error: {e}")
        except ValueError as e:
            print(f"[Attempt {attempt}/{retries}] Invalid input: {e}")
        except (EOFError, KeyboardInterrupt):
            print("\nInput cancelled by user.")
            return None
        else:
            print(f"Accepted: {value}")
            return value
        finally:
            if attempt == retries:
                pass  # place for cleanup/logging if needed
    print("Too many invalid attempts. Giving up.")
    return None


if __name__ == "__main__":
    result = safe_read_int()
    print("Final result:", result)
