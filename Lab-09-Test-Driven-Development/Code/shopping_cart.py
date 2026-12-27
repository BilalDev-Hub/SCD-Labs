class ShoppingCart:
    def __init__(self):
        self.items = {}
        self.discount = 0

    # Add item
    def add_item(self, name, price, quantity):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Invalid product name")

        if isinstance(price, bool) or not isinstance(price, (int, float)):
            raise TypeError("Price must be a number")

        if price <= 0:
            raise ValueError("Price must be positive")

        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise TypeError("Quantity must be an integer")

        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        if name in self.items:
            if self.items[name]["price"] != price:
                raise ValueError("Product price must match")
            self.items[name]["quantity"] += quantity
        else:
            self.items[name] = {
                "price": price,
                "quantity": quantity
            }

    # Remove item
    def remove_item(self, name):
        if name not in self.items:
            raise KeyError("Product not found")

        del self.items[name]

    # Calculate total
    def get_total(self):
        total = 0

        for item in self.items.values():
            total += item["price"] * item["quantity"]

        discount_amount = total * self.discount / 100

        return round(total - discount_amount, 2)

    # Count items
    def get_item_count(self):
        count = 0

        for item in self.items.values():
            count += item["quantity"]

        return count

    # Apply discount
    def apply_discount(self, percentage):
        if isinstance(percentage, bool) or not isinstance(percentage, (int, float)):
            raise TypeError("Discount must be a number")
        if percentage < 0 or percentage > 100:
            raise ValueError("Discount must be between 0 and 100")
        self.discount = percentage


# Example execution
if __name__ == "__main__":
    cart = ShoppingCart()
    cart.add_item("Laptop", 50000, 1)
    cart.add_item("Mouse", 1000, 2)
    print("Total Items:", cart.get_item_count())
    print("Total Price:", cart.get_total())
    cart.apply_discount(10)
    print("After Discount:", cart.get_total())
    cart.remove_item("Mouse")
    print("Final Items:", cart.get_item_count())
    print("Final Total:", cart.get_total())
