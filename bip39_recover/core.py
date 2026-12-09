"""Partial mnemonic recovery, checksum verification and seed expansion."""

import hashlib
import itertools
from pathlib import Path

WORDLIST_SIZE = 2048
ALLOWED_LENGTHS = (12, 15, 18, 21, 24)
MISSING_MARKERS = ("?", "??", "_", "__")
PREVIEW_LIMIT = 256


def lab_wordlist():
    return tuple("word%04d" % index for index in range(WORDLIST_SIZE))


def load_wordlist(path=None):
    if path is None:
        return lab_wordlist()
    tokens = [
        line.strip().lower()
        for line in Path(path).read_text(encoding="utf8").splitlines()
        if line.strip()
    ]
    if len(tokens) != WORDLIST_SIZE:
        raise ValueError("wordlist must contain exactly 2048 words")
    if len(set(tokens)) != WORDLIST_SIZE:
        raise ValueError("wordlist entries must be unique")
    return tuple(tokens)


def _bits_from_bytes(payload):
    return "".join(format(byte, "08b") for byte in payload)


def entropy_to_mnemonic(entropy, words=None):
    words = words or lab_wordlist()
    if len(words) != WORDLIST_SIZE:
        raise ValueError("wordlist must contain 2048 entries")
    bit_length = len(entropy) * 8
    if bit_length not in (128, 160, 192, 224, 256):
        raise ValueError("entropy must contain 128..256 bits")
    checksum_len = bit_length // 32
    checksum = _bits_from_bytes(hashlib.sha256(entropy).digest())[:checksum_len]
    stream = _bits_from_bytes(entropy) + checksum
    indexes = [int(stream[pos:pos + 11], 2) for pos in range(0, len(stream), 11)]
    return " ".join(words[index] for index in indexes)


def _check_indices(indexes):
    bits = "".join(format(index, "011b") for index in indexes)
    entropy_bits = len(bits) * 32 // 33
    entropy = int(bits[:entropy_bits], 2).to_bytes(entropy_bits // 8, "big")
    expected = _bits_from_bytes(hashlib.sha256(entropy).digest())[:len(bits) - entropy_bits]
    return bits[entropy_bits:] == expected, entropy


def mnemonic_to_entropy(phrase, words=None):
    words = words or lab_wordlist()
    tokens = phrase.split()
    if len(tokens) not in ALLOWED_LENGTHS:
        raise ValueError("mnemonic length must be 12, 15, 18, 21 or 24 words")
    lookup = {word: index for index, word in enumerate(words)}
    indexes = []
    for token in tokens:
        if token not in lookup:
            raise ValueError("word not present in active wordlist: " + token)
        indexes.append(lookup[token])
    valid, entropy = _check_indices(indexes)
    if not valid:
        raise ValueError("mnemonic checksum verification failed")
    return entropy


def validate_phrase(phrase, words=None):
    tokens = phrase.split()
    row = {
        "word_count": len(tokens),
        "checksum_valid": False,
        "error": None,
    }
    try:
        entropy = mnemonic_to_entropy(phrase, words=words)
    except ValueError as exc:
        row["error"] = str(exc)
        return row
    row["checksum_valid"] = True
    row["entropy_bits"] = len(entropy) * 8
    return row


def inspect_phrase(phrase, words=None):
    words = words or lab_wordlist()
    tokens = phrase.split()
    missing = [pos for pos, token in enumerate(tokens) if token in MISSING_MARKERS]
    lookup = {word: index for index, word in enumerate(words)}
    known = sum(1 for token in tokens if token in lookup)
    details = {
        "word_count": len(tokens),
        "expected_lengths": list(ALLOWED_LENGTHS),
        "missing_positions": missing,
        "known_words": known,
        "unknown_tokens": [token for token in tokens if token not in lookup and token not in MISSING_MARKERS],
    }
    if not missing and len(tokens) in ALLOWED_LENGTHS:
        details["validation"] = validate_phrase(phrase, words=words)
    return details


def recover_missing(phrase, words=None, max_solutions=PREVIEW_LIMIT):
    words = words or lab_wordlist()
    tokens = phrase.split()
    if len(tokens) not in ALLOWED_LENGTHS:
        raise ValueError("partial mnemonic length is not supported")
    if len(words) != WORDLIST_SIZE:
        raise ValueError("wordlist must contain 2048 entries")
    lookup = {word: index for index, word in enumerate(words)}
    fixed = []
    missing_positions = []
    for position, token in enumerate(tokens):
        if token in MISSING_MARKERS:
            missing_positions.append(position)
            fixed.append(0)
        else:
            if token not in lookup:
                raise ValueError("word not present in active wordlist: " + token)
            fixed.append(lookup[token])
    if len(missing_positions) > 2:
        raise ValueError("at most two missing positions can be searched")
    if not missing_positions:
        valid, _ = _check_indices(fixed)
        return [phrase] if valid else []
    if max_solutions < 1:
        raise ValueError("max_solutions must be positive")
    solutions = []
    if len(missing_positions) == 1:
        slot = missing_positions[0]
        for index in range(len(words)):
            candidate = list(fixed)
            candidate[slot] = index
            valid, _ = _check_indices(candidate)
            if valid:
                rendered = list(tokens)
                rendered[slot] = words[index]
                solutions.append(" ".join(rendered))
                if len(solutions) >= max_solutions:
                    break
        return solutions
    first, second = missing_positions
    for left, right in itertools.product(range(len(words)), repeat=2):
        candidate = list(fixed)
        candidate[first] = left
        candidate[second] = right
        valid, _ = _check_indices(candidate)
        if valid:
            rendered = list(tokens)
            rendered[first] = words[left]
            rendered[second] = words[right]
            solutions.append(" ".join(rendered))
            if len(solutions) >= max_solutions:
                break
    return solutions


def derive_seed(phrase, pass_value=""):
    salt = ("mnemonic" + pass_value).encode("utf8")
    return hashlib.pbkdf2_hmac("sha512", phrase.encode("utf8"), salt, 2048, 64)


def seed_fingerprint(seed):
    return hashlib.sha256(seed).hexdigest()[:16]


def self_test():
    entropy = bytes((index * 13 + 7) % 256 for index in range(16))
    phrase = entropy_to_mnemonic(entropy)
    restored = mnemonic_to_entropy(phrase)
    if restored != entropy:
        return {"ok": False, "stage": "roundtrip"}
    tokens = phrase.split()
    tokens[11] = "?"
    candidates = recover_missing(" ".join(tokens), max_solutions=PREVIEW_LIMIT)
    if phrase not in candidates:
        return {"ok": False, "stage": "recovery"}
    seed = derive_seed(phrase)
    if len(seed) != 64 or seed != derive_seed(phrase):
        return {"ok": False, "stage": "seed"}
    return {"ok": True, "word_count": len(tokens), "candidate_count": len(candidates)}
