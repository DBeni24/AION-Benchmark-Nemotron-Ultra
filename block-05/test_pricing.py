import unittest
from decimal import Decimal
from pricing import quote


class TestPricingQuote(unittest.TestCase):
    """Test cases for the quote function in pricing.py"""

    def test_basic_normal_input_only(self):
        """Test with only normal input tokens"""
        result = quote(1000, 0, 0)
        expected = Decimal('1000') * Decimal('0.00003')
        self.assertEqual(result, expected)

    def test_basic_output_only(self):
        """Test with only output tokens"""
        result = quote(0, 500, 0)
        expected = Decimal('500') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_basic_cached_only(self):
        """Test with only cached tokens (which are part of input)"""
        result = quote(100, 0, 100)
        expected = Decimal('100') * Decimal('0.0000006')
        self.assertEqual(result, expected)

    def test_mixed_normal_and_output(self):
        """Test with normal input and output"""
        result = quote(1000, 500, 0)
        expected = Decimal('1000') * Decimal('0.00003') + Decimal('500') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_mixed_cached_and_output(self):
        """Test with cached input and output"""
        result = quote(200, 100, 200)
        expected = Decimal('200') * Decimal('0.0000006') + Decimal('100') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_mixed_all_three(self):
        """Test with normal, cached, and output tokens"""
        result = quote(1000, 500, 200)
        expected = (Decimal('800') * Decimal('0.00003') +
                    Decimal('200') * Decimal('0.0000006') +
                    Decimal('500') * Decimal('0.00012'))
        self.assertEqual(result, expected)

    def test_zero_tokens(self):
        """Test with all zeros"""
        result = quote(0, 0, 0)
        self.assertEqual(result, Decimal('0'))

    def test_large_numbers(self):
        """Test with large token counts"""
        result = quote(1_000_000, 500_000, 100_000)
        expected = (Decimal('900000') * Decimal('0.00003') +
                    Decimal('100000') * Decimal('0.0000006') +
                    Decimal('500000') * Decimal('0.00012'))
        self.assertEqual(result, expected)

    def test_cached_equals_input(self):
        """Test when all input tokens are cached"""
        result = quote(1000, 100, 1000)
        expected = Decimal('1000') * Decimal('0.0000006') + Decimal('100') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_cached_zero(self):
        """Test with cached_tokens=0 (default)"""
        result = quote(1000, 500)
        expected = Decimal('1000') * Decimal('0.00003') + Decimal('500') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_cached_zero_explicit(self):
        """Test with explicit cached_tokens=0"""
        result = quote(1000, 500, 0)
        expected = Decimal('1000') * Decimal('0.00003') + Decimal('500') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_return_type_is_decimal(self):
        """Test that return type is Decimal"""
        result = quote(1, 1, 1)
        self.assertIsInstance(result, Decimal)

    def test_no_rounding(self):
        """Test that no rounding occurs - exact decimal arithmetic"""
        # These values should produce exact decimal representation
        # input=1, cached=1 => normal=0, cached=1
        result = quote(1, 1, 1)
        expected = Decimal('0') * Decimal('0.00003') + Decimal('1') * Decimal('0.0000006') + Decimal('1') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_precision_many_decimal_places(self):
        """Test precision with values that produce many decimal places"""
        result = quote(333333, 111111, 77777)
        expected = (Decimal('255556') * Decimal('0.00003') +
                    Decimal('77777') * Decimal('0.0000006') +
                    Decimal('111111') * Decimal('0.00012'))
        self.assertEqual(result, expected)


class TestPricingValidation(unittest.TestCase):
    """Test validation and error cases"""

    def test_negative_input_tokens(self):
        """Test negative input_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(-1, 100, 0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_negative_output_tokens(self):
        """Test negative output_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(100, -1, 0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_negative_cached_tokens(self):
        """Test negative cached_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(100, 100, -1)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_cached_greater_than_input(self):
        """Test cached_tokens > input_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(100, 100, 101)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_bool_input_tokens(self):
        """Test bool input_tokens raises ValueError (bool is not int)"""
        with self.assertRaises(ValueError) as cm:
            quote(True, 100, 0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_bool_output_tokens(self):
        """Test bool output_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(100, False, 0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_bool_cached_tokens(self):
        """Test bool cached_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(100, 100, True)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_float_input_tokens(self):
        """Test float input_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(100.0, 100, 0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_float_output_tokens(self):
        """Test float output_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(100, 100.5, 0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_float_cached_tokens(self):
        """Test float cached_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(100, 100, 50.0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_string_input_tokens(self):
        """Test string input_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote('100', 100, 0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_none_input_tokens(self):
        """Test None input_tokens raises ValueError"""
        with self.assertRaises(ValueError) as cm:
            quote(None, 100, 0)
        self.assertEqual(str(cm.exception), 'invalid tokens')

    def test_large_cached_equal_input(self):
        """Test boundary: cached == input is valid"""
        result = quote(1000000, 0, 1000000)
        expected = Decimal('1000000') * Decimal('0.0000006')
        self.assertEqual(result, expected)

    def test_cached_one_more_than_input(self):
        """Test boundary: cached = input + 1 is invalid"""
        with self.assertRaises(ValueError) as cm:
            quote(1000, 0, 1001)
        self.assertEqual(str(cm.exception), 'invalid tokens')


class TestPricingEdgeCases(unittest.TestCase):
    """Additional edge cases"""

    def test_single_token_each(self):
        """Test with 1 token each"""
        result = quote(1, 1, 1)
        expected = Decimal('0') * Decimal('0.00003') + Decimal('1') * Decimal('0.0000006') + Decimal('1') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_input_one_cached_zero(self):
        """Test input=1, cached=0"""
        result = quote(1, 0, 0)
        expected = Decimal('1') * Decimal('0.00003')
        self.assertEqual(result, expected)

    def test_output_one_cached_zero(self):
        """Test output=1, cached=0"""
        result = quote(0, 1, 0)
        expected = Decimal('1') * Decimal('0.00012')
        self.assertEqual(result, expected)

    def test_deterministic_results(self):
        """Test that same inputs always produce same outputs"""
        for _ in range(10):
            result = quote(12345, 67890, 11111)
            expected = (Decimal('12345') - Decimal('11111')) * Decimal('0.00003') + \
                       Decimal('11111') * Decimal('0.0000006') + \
                       Decimal('67890') * Decimal('0.00012')
            self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()