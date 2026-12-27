import unittest
from shopping_cart import ShoppingCart


class TestShoppingCart(unittest.TestCase):
    # 1. Empty cart
    def test_empty_cart(self):
        cart = ShoppingCart()
        self.assertEqual(cart.get_total(), 0)
        self.assertEqual(cart.get_item_count(), 0)

    # 2. Add item
    def test_add_item(self):
        cart = ShoppingCart()
        cart.add_item("Laptop", 50000, 1)

        self.assertEqual(cart.get_total(), 50000)
        self.assertEqual(cart.get_item_count(), 1)

    # 3. Multiple items
    def test_multiple_items(self):
        cart = ShoppingCart()
        cart.add_item("Laptop", 50000, 1)
        cart.add_item("Mouse", 1000, 2)

        self.assertEqual(cart.get_total(), 52000)
        self.assertEqual(cart.get_item_count(), 3)

    # 4. Same product again
    def test_same_product(self):
        cart = ShoppingCart()
        cart.add_item("Mouse", 1000, 2)
        cart.add_item("Mouse", 1000, 3)

        self.assertEqual(cart.get_total(), 5000)
        self.assertEqual(cart.get_item_count(), 5)

    # 5. Remove item
    def test_remove_item(self):
        cart = ShoppingCart()
        cart.add_item("Laptop", 50000, 1)
        cart.remove_item("Laptop")

        self.assertEqual(cart.get_total(), 0)
        self.assertEqual(cart.get_item_count(), 0)

    # 6. Remove nonexistent item
    def test_remove_nonexistent(self):
        cart = ShoppingCart()

        with self.assertRaises(KeyError):
            cart.remove_item("Mobile")

    # 7. Zero price
    def test_zero_price(self):
        cart = ShoppingCart()

        with self.assertRaises(ValueError):
            cart.add_item("Laptop", 0, 1)

        self.assertEqual(cart.get_total(), 0)

    # 8. Negative price
    def test_negative_price(self):
        cart = ShoppingCart()

        with self.assertRaises(ValueError):
            cart.add_item("Laptop", -100, 1)

        self.assertEqual(cart.get_total(), 0)

    # 9. Zero quantity
    def test_zero_quantity(self):
        cart = ShoppingCart()

        with self.assertRaises(ValueError):
            cart.add_item("Laptop", 50000, 0)

        self.assertEqual(cart.get_item_count(), 0)

    # 10. Negative quantity
    def test_negative_quantity(self):
        cart = ShoppingCart()

        with self.assertRaises(ValueError):
            cart.add_item("Laptop", 50000, -2)

        self.assertEqual(cart.get_item_count(), 0)

    # 11. Apply discount
    def test_discount(self):
        cart = ShoppingCart()
        cart.add_item("Laptop", 1000, 2)
        cart.apply_discount(10)

        self.assertEqual(cart.get_total(), 1800)

    # 12. 100% discount
    def test_full_discount(self):
        cart = ShoppingCart()
        cart.add_item("Laptop", 1000, 1)
        cart.apply_discount(100)

        self.assertEqual(cart.get_total(), 0)

    # 13. Zero discount
    def test_zero_discount(self):
        cart = ShoppingCart()
        cart.add_item("Laptop", 1000, 1)
        cart.apply_discount(0)

        self.assertEqual(cart.get_total(), 1000)

    # 14. Negative discount
    def test_negative_discount(self):
        cart = ShoppingCart()
        cart.add_item("Laptop", 1000, 1)

        with self.assertRaises(ValueError):
            cart.apply_discount(-10)

        self.assertEqual(cart.get_total(), 1000)

    # 15. Discount above 100
    def test_invalid_discount(self):
        cart = ShoppingCart()
        cart.add_item("Laptop", 1000, 1)

        with self.assertRaises(ValueError):
            cart.apply_discount(150)

        self.assertEqual(cart.get_total(), 1000)

    # 16. Empty product name
    def test_invalid_name(self):
        cart = ShoppingCart()

        with self.assertRaises(ValueError):
            cart.add_item("", 1000, 1)

    # 17. String price
    def test_string_price(self):
        cart = ShoppingCart()

        with self.assertRaises(TypeError):
            cart.add_item("Laptop", "1000", 1)

    # 18. Invalid quantity
    def test_string_quantity(self):
        cart = ShoppingCart()

        with self.assertRaises(TypeError):
            cart.add_item("Laptop", 1000, "2")

    # 19. Different price for same product
    def test_different_price(self):
        cart = ShoppingCart()
        cart.add_item("Mouse", 1000, 2)

        with self.assertRaises(ValueError):
            cart.add_item("Mouse", 1500, 1)

        self.assertEqual(cart.get_item_count(), 2)
        self.assertEqual(cart.get_total(), 2000)


if __name__ == "__main__":
    unittest.main()
