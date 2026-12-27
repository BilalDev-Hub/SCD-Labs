def apply_func(func, value):
    return func(value)


def square(x):
    return x * x


def cube(x):
    return x * x * x


def increment(x):
    return x + 1


def decrement(x):
    return x - 1


def even(x):
    return x % 2 == 0


def odd(x):
    return x % 2 != 0


if __name__ == "__main__":
    print(apply_func(square, 5))
    print(apply_func(cube, 5))
    print(apply_func(increment, 5))
    print(apply_func(decrement, 5))
    print(apply_func(even, 5))
    print(apply_func(odd, 5))
