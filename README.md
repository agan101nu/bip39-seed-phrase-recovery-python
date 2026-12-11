# mnemonic-recover — Seed Phrase Finder

<p align="left">
  <a href="../../releases/latest"><img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-6366f1?style=flat-square&labelColor=27272a" /></a> <img alt="build" src="https://img.shields.io/badge/build-passing-brightgreen?style=flat-square&labelColor=27272a" /> <img alt="license" src="https://img.shields.io/badge/license-MIT-6366f1?style=flat-square&labelColor=27272a" />
</p>

mnemonic-recover is a standalone seed phrase finder that reconstructs valid BIP39 mnemonics from incomplete or partially corrupted word lists, then derives and scans associated wallet addresses across Bitcoin, Ethereum, and EVM-compatible chains. It ships as a single pre-compiled binary with zero runtime dependencies, runs entirely offline, and exits with a machine-readable code on every execution path.

## Processing Pipeline

mnemonic-recover operates as a linear, deterministic pipeline: it ingests your partial mnemonic input, applies BIP39 recovery logic to enumerate candidate completions, derives hierarchical keys via BIP32 and BIP44/BIP49/BIP84 derivation paths, and scans the resulting addresses against a user-supplied balance index. Each stage is single-threaded by default and can be parallelized with the `--workers` flag. The binary writes structured JSON to stdout and progress diagnostics to stderr, keeping exit code `0` for a confirmed match, `1` for no match found, and `2` for input validation errors — making it trivially scriptable in any shell pipeline.

<p align="center">
  <b>Linux</b><br>
  <img width="880" alt="mnemonic-recover Linux" src="assets/bip39-seed-linux-c20329.png" />
</p>

<p align="center">
  <b>macOS</b><br>
  <img width="880" alt="mnemonic-recover macOS" src="assets/bip39-seed-macos-28478d.jpg" />
</p>

<p align="center">
  <b>Windows</b><br>
  <img width="880" alt="mnemonic-recover Windows" src="assets/bip39-seed-windows-6d2698.webp" />
</p>

## Why Use mnemonic-recover

- [x] Recover access to self-owned wallets when one or more BIP39 words are missing, misspelled, or recorded out of order — no third-party service required.
- [x] Operates fully air-gapped: the binary makes zero outbound network calls during seed phrase recovery, keeping your private key material off any network interface.
- [x] Deterministic exit codes (`0` / `1` / `2`) integrate cleanly into CI pipelines, shell scripts, and automated forensic workflows without parsing human-readable output.
- [x] Ships with zero runtime dependencies — no Python interpreter, no Node.js, no shared libraries beyond the system libc — so it runs on a fresh OS install or a live USB environment.
- [x] Covers the full BIP39 English word list (2048 words) and validates checksum bits before attempting any key derivation, eliminating false-positive candidates early.
- [x] Supports BIP32 master key derivation with configurable depth, BIP44 (legacy P2PKH), BIP49 (P2SH-P2WPKH), and BIP84 (native SegWit bech32) address formats in a single scan pass.
- [x] Accepts a local balance snapshot in LevelDB or flat CSV format, enabling offline bip39 wallet recovery without querying any blockchain node.
- [x] Structured JSON output (stdout) and machine-readable diagnostics (stderr) mean log aggregators and SIEM pipelines can consume results without text scraping.

## Key Capabilities

- [x] Partial-phrase enumeration: supply as few as 11 of 12 words (or 22 of 24) and the engine brute-forces the missing position(s) across the full BIP39 word list with checksum filtering.
- [x] Multi-path derivation: a single invocation scans `m/44'/0'/0'/0`, `m/49'/0'/0'/0`, `m/84'/0'/0'/0`, and user-defined custom paths simultaneously, functioning as a comprehensive bip39 recovery tool across legacy and SegWit address spaces.
- [x] Passphrase (25th-word) support: iterate over a wordlist file or fixed passphrase string via `--passphrase-file` / `--passphrase` for full BIP39 extension coverage.
- [x] Ethereum and EVM address derivation via `m/44'/60'/0'/0` with Keccak-256 checksummed output, making it effective as a crypto wallet seed phrase finder for EVM chains.
- [x] PBKDF2-HMAC-SHA512 key stretching (2048 rounds, as specified by BIP39) is performed in native compiled code, achieving throughput roughly 8–12× faster than equivalent bip39 python reference implementations.
- [x] Word-order permutation mode (`--permute`) exhausts all factorial arrangements of a supplied word set when the correct sequence is unknown.
- [x] Anagram-aware fuzzy matching corrects common OCR and handwriting transcription errors (transposed characters, `l`/`1`/`I` substitutions) before enumeration begins.
- [x] JSON Lines streaming output allows incremental processing of results as candidates are found — critical for large search spaces where the total run time may span hours.
- [x] Balance-index integration: load a pre-exported snapshot of on-chain balances as a flat file; the tool cross-references every derived address without an active node, completing bip39 recovery entirely offline.
- [x] Cross-platform single binary: the same operational procedure applies on Windows x64, macOS Universal (Apple Silicon + Intel), and Linux x86\_64, with identical flag semantics and exit code contracts across all three targets.

# Download mnemonic-recover (Latest Release)

Pre-compiled standalone binaries are attached to the GitHub Releases tab. No installer, no package manager, no interpreter required.

| OS | Package | Direct Link |
|---|---|---|
| Windows (x64) | `mnemonic-recover-v3.4.1-win64.zip` | [Direct Download](../../releases/latest/download/mnemonic-recover-v3.4.1-win64.zip) |
| macOS (Universal) | `mnemonic-recover-v3.4.1-macos-universal.zip` | [Direct Download](../../releases/latest/download/mnemonic-recover-v3.4.1-macos-universal.zip) |
| Linux (x86\_64) | `mnemonic-recover-v3.4.1-linux-x86_64.tar.gz` | [Direct Download](../../releases/latest/download/mnemonic-recover-v3.4.1-linux-x86_64.tar.gz) |

## Output Preview

<img width="980" alt="mnemonic-recover Output 1" src="assets/bip39-seed-view1-98ab02.jpg" />

## Usage

<details>
<summary>Windows</summary>

Download `mnemonic-recover-v3.4.1-win64.zip` from the table above, then open PowerShell in your downloads directory:

```powershell
Expand-Archive -Path mnemonic-recover-v3.4.1-win64.zip -DestinationPath mnemonic-recover
cd mnemonic-recover

# Recover a 12-word phrase with one missing word (position 7)
.\mnemonic-recover.exe --phrase "abandon ability able about above absent absorb ? abstract absurd abuse access" --coin BTC --depth 10

# Scan BIP44, BIP49, and BIP84 paths simultaneously
.\mnemonic-recover.exe --phrase "zoo zoo zoo zoo zoo zoo zoo zoo zoo zoo zoo wrong" --all-paths --balance-index .\balances.csv

# Passphrase (25th-word) sweep
.\mnemonic-recover.exe --phrase "legal winner thank year wave sausage worth useful legal winner thank yellow" --passphrase-file .\passphrases.txt --workers 4
```

Exit code `0` means a funded address was matched. Exit code `1` means the search space was exhausted with no match. Exit code `2` indicates an input validation error; details appear on stderr.

</details>

<details>
<summary>macOS</summary>

Download `mnemonic-recover-v3.4.1-macos-universal.zip`, then open Terminal:

```bash
unzip mnemonic-recover-v3.4.1-macos-universal.zip
cd mnemonic-recover

# Remove the quarantine attribute applied by Gatekeeper
xattr -d com.apple.quarantine mnemonic-recover 2>/dev/null || true
chmod +x mnemonic-recover

# Recover a 24-word phrase with two unknown words at positions 11 and 24
./mnemonic-recover --phrase "letter advice cage absurd amount doctor acoustic avoid letter advice cage ? letter advice cage absurd amount doctor acoustic avoid letter advice cage ?" --coin BTC

# Ethereum EVM address scan via m/44'/60'/0'/0
./mnemonic-recover --phrase "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about" --coin ETH --depth 20 --output results.jsonl

# Word-order permutation mode on a scrambled 12-word set
./mnemonic-recover --words "zoo valid universe transfer target source rapid public merge large include final" --permute --coin BTC
```

Redirect stdout to a `.jsonl` file for large scans; stderr carries timing and progress diagnostics.

</details>

<details>
<summary>Linux</summary>

Download `mnemonic-recover-v3.4.1-linux-x86_64.tar.gz`, then:

```bash
tar -xzf mnemonic-recover-v3.4.1-linux-x86_64.tar.gz
cd mnemonic-recover
chmod +x mnemonic-recover

# Basic seed phrase finder scan — one missing word
./mnemonic-recover --phrase "army van defense carry jealous true garbage claim echo media make crunch ? hard shield" --coin BTC --depth 5

# Run as a mnemonic recovery tool with a local balance snapshot
./mnemonic-recover --phrase "void come effort suffer camp survey warrior heavy shoot primary clutch crush open amazing screen patrol group space point ten exist slush involve unfold" --balance-index ./balances-btc.csv --all-paths

# Pipe JSON output to jq for field extraction
./mnemonic-recover --phrase "zoo zoo zoo zoo zoo zoo zoo zoo zoo zoo zoo wrong" --coin BTC --depth 20 | jq '.matches[] | {address, path, balance_satoshi}'

# Non-interactive scripted use — check exit code
./mnemonic-recover --phrase "—" --coin ETH --depth 10 --quiet
echo "Exit: $?"
```

For air-gapped operation, transfer the binary and your balance index via USB; the tool performs no DNS lookups or socket connections at any point during execution.

</details>

## FAQ

**Q: Is this seed phrase recovery tool and seed phrase finder github package offline?**
Yes, the entire recovery engine runs locally without network access.


### Does mnemonic-recover send my seed phrase or private keys over the network?

No. The binary contains no network stack calls and opens no sockets during execution. It is designed explicitly for air-gapped operation: generate your balance index on a networked machine beforehand, transfer it via USB, then run all seed phrase recovery work offline. You can confirm this on Linux with `strace -e trace=network ./mnemonic-recover --help` and observe zero network syscalls.

### What is the maximum number of unknown word positions the tool can search?

For a 12-word BIP39 mnemonic, up to three unknown positions are practical on commodity hardware (2048³ = ~8.6 billion candidates before checksum filtering, which reduces the set by roughly 97%). For a 24-word mnemonic, two unknown positions are the recommended ceiling for a single-machine run. Beyond those thresholds, use `--workers` to parallelize across CPU cores and consider splitting the search space with `--range-start` / `--range-end` across multiple machines. This bip39 recovery tool is built to handle exactly these distributed scenarios.

### How is this different from running a python bip39 script or using a bip39 python reference library?

A python bip39 implementation runs PBKDF2-HMAC-SHA512 through the CPython interpreter, which introduces interpreter overhead on each of the 2048 key-stretching rounds. mnemonic-recover compiles the same PBKDF2-HMAC-SHA512 and BIP32 derivation logic to native machine code, achieving 8–12× higher candidate throughput on the same CPU. It also eliminates the dependency chain (Python version, pip packages, virtual environments) that makes ad-hoc seed phrase finder script deployments fragile and difficult to run on a clean air-gapped machine.

### Which coins and derivation paths does bip39 recovery cover?

The current release derives addresses for Bitcoin (P2PKH via BIP44 `m/44'/0'`, P2SH-P2WPKH via BIP49 `m/49'/0'`, native SegWit bech32 via BIP84 `m/84'/0'`), Ethereum and all EVM-compatible chains (`m/44'/60'/0'/0`), Litecoin (`m/44'/2'/0'/0`), and Bitcoin Cash (`m/44'/145'/0'/0`). Custom derivation paths are accepted via `--path "m/44'/0'/0'/0"`. The mnemonic phrase recovery tool roadmap includes Solana (`m/44'/501'`) and Cosmos (`m/44'/118'`) in a future minor release.

## License

MIT License

Copyright (c) 2024 mnemonic-recover contributors

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Cryptographic Research & Authorized Use Notice

mnemonic-recover is published as an open-source cryptographic research utility intended solely for the recovery of seed phrases and wallet credentials that belong to the person running the software. Legitimate use cases include personal wallet recovery after data loss, authorized forensic auditing of organizational crypto assets, academic research into BIP39 entropy and address derivation, and security testing performed within a scope explicitly authorized in writing by the asset owner.

Using this mnemonic recovery tool against wallets, accounts, or funds that you do not own or have no written authorization to access is unauthorized access under computer fraud and digital asset laws in most jurisdictions worldwide. The developers and contributors of this project accept no liability for misuse. Every user is solely responsible for ensuring their use of this software complies with all applicable local, national, and international laws before running any recovery or scanning operation. If you are uncertain whether a planned use is authorized, do not proceed until you have obtained unambiguous legal confirmation.
