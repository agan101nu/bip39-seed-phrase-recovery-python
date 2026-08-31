import tempfile
import unittest
from pathlib import Path

from bip39_recover import core


class Bip39RecoverTests(unittest.TestCase):
    def test_entropy_roundtrip_lengths(self):
        for length in core.ALLOWED_LENGTHS:
            size = (length * 11 * 32 // 33) // 8
            entropy = bytes((index * 19 + 3) % 256 for index in range(size))
            phrase = core.entropy_to_mnemonic(entropy)
            self.assertEqual(len(phrase.split()), length)
            self.assertEqual(core.mnemonic_to_entropy(phrase), entropy)

    def test_checksum_detects_invalid_phrase(self):
        phrase = core.entropy_to_mnemonic(bytes(16))
        tokens = phrase.split()
        tokens[-1] = core.lab_wordlist()[9] if tokens[-1] != core.lab_wordlist()[9] else core.lab_wordlist()[10]
        result = core.validate_phrase(" ".join(tokens))
        self.assertFalse(result["checksum_valid"])
        with self.assertRaises(ValueError):
            core.mnemonic_to_entropy(" ".join(tokens))

    def test_single_missing_word_recovery(self):
        phrase = core.entropy_to_mnemonic(bytes(range(16)))
        tokens = phrase.split()
        original = tokens[5]
        tokens[5] = "?"
        matches = core.recover_missing(" ".join(tokens), max_solutions=core.PREVIEW_LIMIT)
        self.assertIn(phrase, matches)
        self.assertTrue(any(match.split()[5] == original for match in matches))
        self.assertTrue(all(core.validate_phrase(match)["checksum_valid"] for match in matches))

    def test_two_missing_words_returns_valid_candidates(self):
        phrase = core.entropy_to_mnemonic(bytes(range(16)))
        tokens = phrase.split()
        tokens[3] = "?"
        tokens[9] = "?"
        matches = core.recover_missing(" ".join(tokens), max_solutions=8)
        self.assertGreater(len(matches), 0)
        self.assertTrue(all(core.validate_phrase(match)["checksum_valid"] for match in matches))
        self.assertTrue(all(match.split()[3] != "?" and match.split()[9] != "?" for match in matches))

    def test_seed_derivation_and_inspection(self):
        phrase = core.entropy_to_mnemonic(bytes(range(16)))
        seed = core.derive_seed(phrase)
        self.assertEqual(len(seed), 64)
        self.assertEqual(seed, core.derive_seed(phrase))
        self.assertNotEqual(seed, core.derive_seed(phrase, "alt"))
        details = core.inspect_phrase(phrase)
        self.assertEqual(details["missing_positions"], [])
        self.assertEqual(details["known_words"], 12)
        self.assertTrue(details["validation"]["checksum_valid"])

    def test_custom_wordlist_loading(self):
        custom = tuple("term%04d" % index for index in range(core.WORDLIST_SIZE))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "words.txt"
            path.write_text("\n".join(custom) + "\n", encoding="utf8")
            loaded = core.load_wordlist(path)
            self.assertEqual(loaded, custom)
            phrase = core.entropy_to_mnemonic(bytes(16), words=loaded)
            self.assertTrue(phrase.startswith("term"))
            self.assertEqual(core.mnemonic_to_entropy(phrase, words=loaded), bytes(16))
        with self.assertRaises(OSError):
            core.load_wordlist(Path(tmp) / "missing.txt")

    def test_builtin_self_test(self):
        result = core.self_test()
        self.assertTrue(result["ok"])
        self.assertEqual(result["word_count"], 12)


if __name__ == "__main__":
    unittest.main()
