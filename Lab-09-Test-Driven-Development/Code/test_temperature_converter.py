import pytest
from temperature_converter import cal, far


# =================================
# 1. Fahrenheit to Celsius
# =================================
@pytest.mark.parametrize("value, expected", [
    (32, 0),
    (212, 100),
    (0, -17.78),
    (77, 25),
    (98.6, 37),
    (-40, -40),
    (-459.67, -273.15),
    (50.5, 10.28),
    (1000, 537.78),
    (-500, -295.56),
])
def test_cal(value, expected):
    assert round(cal(value), 2) == expected


# =================================
# 2. Celsius to Fahrenheit
# =================================
@pytest.mark.parametrize("value, expected", [
    (0, 32),
    (100, 212),
    (-17.78, 0),
    (25, 77),
    (37, 98.6),
    (-40, -40),
    (-273.15, -459.67),
    (10.5, 50.9),
    (500, 932),
    (-300, -508),
])
def test_far(value, expected):
    assert round(far(value), 2) == expected


# =================================
# 3. Invalid input corner cases
# =================================
@pytest.mark.parametrize("value", [
    None,
    "",
    "100",
    [],
    [100],
    (100,),
    True,
    False,
])
def test_invalid_cal(value):
    with pytest.raises(TypeError):
        cal(value)


@pytest.mark.parametrize("value", [
    None,
    "",
    "100",
    [],
    [100],
    (100,),
    True,
    False,
])
def test_invalid_far(value):
    with pytest.raises(TypeError):
        far(value)


# =================================
# 4. NaN and Infinity tests
# =================================
@pytest.mark.parametrize("value", [
    float("nan"),
    float("inf"),
    float("-inf"),
])
def test_special_cal(value):
    with pytest.raises(ValueError):
        cal(value)


@pytest.mark.parametrize("value", [
    float("nan"),
    float("inf"),
    float("-inf"),
])
def test_special_far(value):
    with pytest.raises(ValueError):
        far(value)


# =================================
# 5. Extremely large values
# =================================
def test_large_cal():
    assert cal(1e100) > 0


def test_large_far():
    assert far(1e100) > 0


# =================================
# 6. Extremely small values
# =================================
def test_small_cal():
    assert round(cal(1e-100), 2) == -17.78


def test_small_far():
    assert round(far(1e-100), 2) == 32


# =================================
# 7. Zero input tests
# =================================
def test_zero_cal():
    assert cal(0) == pytest.approx(-17.7777778)


def test_zero_far():
    assert far(0) == 32


# =================================
# 8. Integer and decimal tests
# =================================
def test_integer_input():
    assert cal(100) == pytest.approx(37.7777778)


def test_decimal_input():
    assert far(10.5) == pytest.approx(50.9)
