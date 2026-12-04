import unittest
from decimal import Decimal
from core import matches, parse_products, extract_query, scan


class CatalogPrecisionTest(unittest.TestCase):
    def test_numeric_qualifiers(self):
        for query, name in [('Кофе 250 г', 'Кофе 1250 г'), ('Молоко 2 л', 'Молоко 1 л'),
                            ('Сыр 1,5 кг', 'Сыр 1,25 кг'), ('Витамин B12', 'Витамин B123')]:
            with self.subTest(query=query, name=name):
                self.assertFalse(matches(query, {'name': name}))
        for query, name in [('Кофе 250 г', 'Кофе 250г'), ('Молоко 2 л', 'Молоко 2 л'),
                            ('Сыр 1,5 кг', 'Сыр 1.5 кг'), ('Витамин B12', 'Витамин B12'), ('Ёжик', 'Ежик')]:
            with self.subTest(query=query, name=name):
                self.assertTrue(matches(query, {'name': name}))
        self.assertTrue(matches('4601234567890', {'code': '4601234567890'}))

    def test_explicit_invalid_nested_price_is_not_replaced(self):
        for value in (0, False, '', 'bad'):
            with self.subTest(value=value):
                self.assertEqual(parse_products([{'name': 'Кофе', 'current_price': {'value': value, 'amount': 99}}]), [])
        for wrapper in ({'amount': '99,90'}, {'value': None, 'amount': '99,90'}, {'value': '99,90', 'amount': 100}):
            self.assertEqual(parse_products([{'name': 'Кофе', 'current_price': wrapper}])[0]['price'], Decimal('99.90'))

    def test_hashtags_are_not_product_queries(self):
        self.assertEqual(extract_query('#скидки\nКофе 250 г'), 'Кофе 250 г')
        self.assertEqual(extract_query('🔥 #акция\nКофе 250 г'), 'Кофе 250 г')
        self.assertEqual(extract_query('#кофе'), '')

    def test_scan_does_not_offer_wrong_pack_size(self):
        class Provider:
            def call(self, tool, args):
                return [{'name': 'Кофе 1250 г', 'price': 50, 'stock': 1},
                        {'name': 'Кофе 250 г', 'price': 99, 'stock': 1}]
        report = scan(Provider(), [{'id': '1', 'address': 'fixture'}], 'Кофе 250 г')
        self.assertEqual([p['price'] for p in report.matches], [Decimal('99')])
