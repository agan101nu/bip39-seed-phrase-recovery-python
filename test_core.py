import tempfile
import unittest
from pathlib import Path

from bip39_recover import core


class Bip39RecoverTests(unittest.TestCase):
    def test_entropy_roundtrip_lengths(self):
