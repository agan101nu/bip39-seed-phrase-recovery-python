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
