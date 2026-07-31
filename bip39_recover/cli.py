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
