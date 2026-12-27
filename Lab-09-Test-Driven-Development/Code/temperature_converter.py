import math


def _validate_temperature(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Temperature must be a real number")
    if math.isnan(value) or math.isinf(value):
        raise ValueError("Temperature must be a finite number")


# Fahrenheit to Celsius
def cal(fahrenheit):
    _validate_temperature(fahrenheit)
    return (fahrenheit - 32) * (5 / 9)


# Celsius to Fahrenheit
def far(celsius):
    _validate_temperature(celsius)
    return (celsius * (9 / 5)) + 32


# Aliases matching the task specification
to_celsius = cal
to_fahrenheit = far


if __name__ == "__main__":
    print("Fahrenheit to Celsius:")
    print(cal(32))
    print(cal(212))
    print(cal(98.6))
    print(cal(-40))

    print("\nCelsius to Fahrenheit:")
    print(far(0))
    print(far(100))
    print(far(37))
    print(far(-40))
