# ============================================================
# File: test_diagnostics.py
# Version: 0.1.0
# Author: Andrew (AJPnKW)
# Created: 2025-09-13
# Description: Unit tests for diagnostics module
# ============================================================

# [0] Imports
import unittest
from modules import diagnostics

# [1] Diagnostics Tests

# [1.1] Test scan_networks()
class TestScanNetworks(unittest.TestCase):
    def test_scan_returns_list(self):
        result = diagnostics.scan_networks()
        self.assertIsInstance(result, list)

# [1.2] Test check_signal_strength()
class TestSignalStrength(unittest.TestCase):
    def test_signal_strength_format(self):
        result = diagnostics.check_signal_strength("TestNet")
        self.assertIn("strength", result)
        self.assertEqual(result["network"], "TestNet")

if __name__ == "__main__":
    unittest.main()
