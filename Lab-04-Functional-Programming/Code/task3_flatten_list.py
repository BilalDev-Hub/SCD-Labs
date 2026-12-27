def flatten_list(nested):
    if not nested:
        return []
    first, rest = nested[0], nested[1:]
    if isinstance(first, list):
        return flatten_list(first) + flatten_list(rest)
    return [first] + flatten_list(rest)


if __name__ == "__main__":
    print(flatten_list([1, [2, [3, 4], 5]]))
