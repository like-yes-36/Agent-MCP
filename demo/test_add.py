import unittest

from add import add


class TestAdd(unittest.TestCase):
    def test_positive_numbers(self):
        self.assertEqual(add(2, 3), 5)

    def test_negative_numbers(self):
        self.assertEqual(add(-2, -3), -5)

    def test_two_zeros(self):
        self.assertEqual(add(0, 0), 0)

    def test_opposite_numbers(self):
        self.assertEqual(add(-2, 2), 0)
