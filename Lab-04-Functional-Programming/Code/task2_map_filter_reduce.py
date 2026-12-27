from functools import reduce

print("\n=== TASK 2 ===")
marks = [45, 78, 32, 90, 56, 61, 48, 85, 39, 70]  # 10 elements
print("Original marks :", marks)

# map(): curve by +5 (add 5 marks, capped at 100)
curved = list(map(lambda m: min(m + 5, 100), marks))
print("Curved (+5)    :", curved)

# filter(): keep passing marks (>= 50)
passing = list(filter(lambda m: m >= 50, curved))
print("Passing (>=50) :", passing)

# reduce(): average of the passing marks
total = reduce(lambda a, b: a + b, passing)
average = total / len(passing)
print(f"Sum of passing : {total}")
print(f"Average mark   : {average:.2f}")
