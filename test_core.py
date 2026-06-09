import tempfile
import unittest
from pathlib import Path

from bip39_recover import core


class Bip39RecoverTests(unittest.TestCase):
    def test_entropy_roundtrip_lengths(self):
        for length in core.ALLOWED_LENGTHS:
            size = (length * 11 * 32 // 33) // 8
            entropy = bytes((index * 19 + 3) % 256 for index in range(size))
