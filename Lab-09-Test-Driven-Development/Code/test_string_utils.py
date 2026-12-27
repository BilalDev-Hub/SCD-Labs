import pytest
from string_utils import reverse_string, is_palindrome, count_vowels


# Test reverse_string()
@pytest.mark.parametrize("value, expected", [
    ("hello", "olleh"),
    ("Python", "nohtyP"),
    ("abc", "cba"),
    ("a", "a"),
    ("", ""),
    ("12345", "54321"),
    ("hello world", "dlrow olleh"),
    ("madam", "madam"),
    ("Hello!", "!olleH"),
])
def test_reverse_string(value, expected):
    assert reverse_string(value) == expected


# Test is_palindrome()
@pytest.mark.parametrize("value, expected", [
    ("madam", True),
    ("level", True),
    ("racecar", True),
    ("hello", False),
    ("python", False),
    ("a", True),
    ("", True),
    ("12321", True),
    ("Madam", True),
    ("nurses run", True),
])
def test_is_palindrome(value, expected):
    assert is_palindrome(value) == expected


# Test count_vowels()
@pytest.mark.parametrize("value, expected", [
    ("hello", 2),
    ("python", 1),
    ("AEIOU", 5),
    ("education", 5),
    ("sky", 0),
    ("", 0),
    ("apple", 2),
    ("HELLO WORLD", 3),
    ("beautiful", 5),
    ("12345", 0),
])
def test_count_vowels(value, expected):
    assert count_vowels(value) == expected
