"""
Demonstrates unittest TestSuite — aggregating multiple test cases.

Run with:
    python test_suite.py -v
"""
import unittest
from test_helpers_unittest import (
    TestStripPassword,
    TestValidatePasswordStrength,
    TestHashPassword,
)


def create_test_suite():
    """Create and return a combined test suite."""
    suite = unittest.TestSuite()

    # Add individual test methods
    suite.addTest(TestStripPassword('test_strip_whitespace'))
    suite.addTest(TestHashPassword('test_deterministic_hash'))

    # Or add all tests from a class
    suite.addTests(
        unittest.TestLoader().loadTestsFromTestCase(TestValidatePasswordStrength)
    )

    return suite


if __name__ == '__main__':
    suite = create_test_suite()
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)
