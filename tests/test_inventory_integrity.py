"""Regression tests for contradictory inventory and invalid offer prices."""
import unittest
from core import _availability, parse_products

class InventoryIntegrityTest(unittest.TestCase):
    def test_conflicting_inventory_is_unknown(self):
        for row in ({"stock": 2, "available": False},
                    {"stock": 0, "quantity": 3},
                    {"in_stock": True, "is_available": False},
                    {"stock": -1}, {"stock": float("nan")},
                    {"stock": float("inf")}, {"stock": "0", "in_stock": True}):
            with self.subTest(row=row):
                self.assertEqual(_availability(row), "не подтверждено")
    def test_unambiguous_inventory(self):
        self.assertEqual(_availability({"stock": 2, "available": True}), "есть")
        self.assertEqual(_availability({"stock": 0, "in_stock": False}), "нет")
        self.assertEqual(_availability({"name": "кофе"}), "не подтверждено")
        self.assertEqual(_availability({"stock": None, "in_stock": True}), "есть")
    def test_invalid_current_price_not_promoted(self):
        for bad in (0, False, -3, "NaN", "unknown"):
            self.assertEqual(parse_products([{"name":"кофе","current_price":bad,"regular_price":99,"stock":2}]), [])
        self.assertEqual(parse_products([{"name":"кофе","current_price":99,"price":150}])[0]["price"],99)
        self.assertEqual(parse_products([{"name":"кофе","regular_price":150}])[0]["price"],150)
