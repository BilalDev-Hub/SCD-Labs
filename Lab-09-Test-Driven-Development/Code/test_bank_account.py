import pytest
from bank_account import BankAccount


# Test initial balance
def test_initial_balance():
    account = BankAccount()
    assert account.get_balance() == 0


# Test deposit
def test_deposit():
    account = BankAccount()
    account.deposit(1000)
    assert account.get_balance() == 1000


# Test multiple deposits
def test_multiple_deposits():
    account = BankAccount()
    account.deposit(500)
    account.deposit(300)
    assert account.get_balance() == 800


# Test withdrawal
def test_withdraw():
    account = BankAccount()
    account.deposit(1000)
    account.withdraw(400)
    assert account.get_balance() == 600


# Test full withdrawal
def test_full_withdrawal():
    account = BankAccount()
    account.deposit(500)
    account.withdraw(500)
    assert account.get_balance() == 0


# Test zero deposit
def test_zero_deposit():
    account = BankAccount()
    with pytest.raises(ValueError):
        account.deposit(0)
    assert account.get_balance() == 0


# Test negative deposit
def test_negative_deposit():
    account = BankAccount()
    with pytest.raises(ValueError):
        account.deposit(-100)
    assert account.get_balance() == 0


# Test zero withdrawal
def test_zero_withdraw():
    account = BankAccount()
    account.deposit(500)
    with pytest.raises(ValueError):
        account.withdraw(0)
    assert account.get_balance() == 500


# Test negative withdrawal
def test_negative_withdraw():
    account = BankAccount()
    account.deposit(500)
    with pytest.raises(ValueError):
        account.withdraw(-100)
    assert account.get_balance() == 500


# Test insufficient balance
def test_insufficient_balance():
    account = BankAccount()
    account.deposit(500)

    with pytest.raises(ValueError):
        account.withdraw(1000)

    assert account.get_balance() == 500


# Test invalid string deposit
def test_invalid_deposit():
    account = BankAccount()

    with pytest.raises(TypeError):
        account.deposit("100")

    assert account.get_balance() == 0


# Test invalid string withdrawal
def test_invalid_withdraw():
    account = BankAccount()
    account.deposit(500)

    with pytest.raises(TypeError):
        account.withdraw("100")

    assert account.get_balance() == 500
