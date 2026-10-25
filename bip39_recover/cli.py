"""Command line entry point for the offline mnemonic recovery toolkit."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__, core


def build_parser():
    parser = argparse.ArgumentParser(
        prog="phrase-recover",
        description="Offline BIP39 missing-word recovery, checksum validation and seed fingerprint tool.",
    )
    parser.add_argument("--version", action="version", version="phrase-recover " + __version__)
    parser.add_argument(
        "--mode", choices=("validate", "recover", "seed", "inspect"), default="validate",
        help="Operation mode, default validate",
    )
    parser.add_argument(
        "--phrase", default=None,
        help="Space-separated mnemonic words with ? marking missing positions",
    )
    parser.add_argument(
        "--wordlist", default=None,
        help="Optional path to a local 2048-line wordlist file",
    )
    parser.add_argument(
        "--missing-count", dest="missing_count", type=int, choices=(1, 2), default=1,
        help="Expected number of missing placeholders in recover mode, default 1",
    )
    parser.add_argument(
        "--passphrase", default="",
        help="Optional PBKDF2 salt suffix used by seed mode",
    )
    parser.add_argument(
        "--format", choices=("text", "json"), default="text",
        help="Report encoding, default text",
    )
    parser.add_argument(
        "--out", default=None,
        help="Optional path for writing the JSON report",
    )
    parser.add_argument(
        "--self-test", dest="self_test", action="store_true",
        help="Run the built-in roundtrip and recovery checks",
    )
    return parser


def _print_result(payload, fmt):
    if fmt == "json":
        print(json.dumps(payload, indent=2, sort_keys=True))
        return
    for key in ("mode", "word_count", "checksum_valid", "candidates_scanned", "matches_found", "seed_fingerprint", "recovered"):
        if key in payload:
            value = payload[key]
            if isinstance(value, bool):
                value = "valid" if value else "invalid"
            print("%s: %s" % (key, value))


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        result = core.self_test()
        print(json.dumps(result, sort_keys=True))
        return 0 if result.get("ok") else 1
    if not args.phrase:
        parser.error("--phrase is required unless --self-test is used")
    try:
        words = core.load_wordlist(args.wordlist)
        payload = {"mode": args.mode, "tool": "phrase-recover " + __version__}
        if args.mode == "validate":
            validation = core.validate_phrase(args.phrase, words=words)
            payload.update(validation)
            code = 0 if validation["checksum_valid"] else 1
        elif args.mode == "inspect":
            payload.update(core.inspect_phrase(args.phrase, words=words))
            code = 0
        elif args.mode == "recover":
            placeholders = sum(1 for token in args.phrase.split() if token in core.MISSING_MARKERS)
            payload["missing_positions"] = placeholders
            matches = core.recover_missing(
                args.phrase, words=words, max_solutions=core.PREVIEW_LIMIT
            )
            payload["candidates_scanned"] = core.WORDLIST_SIZE
            payload["matches_found"] = len(matches)
            if matches:
                payload["recovered"] = matches[0]
                payload["checksum_valid"] = True
            else:
                payload["checksum_valid"] = False
            code = 0 if matches else 1
        else:
            phrase = args.phrase.replace("?", "").strip()
            entropy = core.mnemonic_to_entropy(phrase, words=words)
            seed = core.derive_seed(phrase, args.passphrase)
            payload["entropy_bits"] = len(entropy) * 8
            payload["seed_fingerprint"] = core.seed_fingerprint(seed)
            payload["checksum_valid"] = True
            code = 0
        if args.out:
            target = Path(args.out)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf8")
        _print_result(payload, args.format)
        return code
    except (ValueError, OSError) as exc:
        print("error:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
