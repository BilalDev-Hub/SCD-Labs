# Reverse a string
def reverse_string(s):
    return s[::-1]


# Check palindrome
def is_palindrome(s):
    s = s.lower().replace(" ", "")
    return s == s[::-1]


# Count vowels
def count_vowels(s):
    vowels = "aeiouAEIOU"
    count = 0

    for char in s:
        if char in vowels:
            count += 1

    return count


if __name__ == "__main__":
    print("Reverse String:")
    print(reverse_string("hello"))

    print("\nPalindrome:")
    print(is_palindrome("madam"))
    print(is_palindrome("hello"))

    print("\nCount Vowels:")
    print(count_vowels("hello"))
    print(count_vowels("education"))
