class BankAccount:
    # Initial balance is zero
    def __init__(self):
        self.balance = 0

    # Deposit money
    def deposit(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("Amount must be a number")

        if amount <= 0:
            raise ValueError("Deposit must be positive")

        self.balance += amount
        print("Amount deposited:", amount)

    # Withdraw money
    def withdraw(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("Amount must be a number")

        if amount <= 0:
            raise ValueError("Withdrawal must be positive")

        if amount > self.balance:
            raise ValueError("Insufficient balance")

        self.balance -= amount
        print("Amount withdrawn:", amount)

    # Get current balance
    def get_balance(self):
        return self.balance


if __name__ == "__main__":
    account = BankAccount()
    print("Initial Balance:", account.get_balance())
    account.deposit(1000)
    account.withdraw(300)
    print("Final Balance:", account.get_balance())
