# BIP39 Recovery Tool for Python — Missing Mnemonic Word Finder & Checksum Rebuilder

`Release: v3.4.1-stable` · `Engine: Offline Checksum Search` · `Package: Standalone Archives + Python CLI` · `OS Targets: Windows | macOS | Linux` · `License: MIT`

This offline utility is a **bip39 recovery tool** built for engineers who need to validate partial BIP39 mnemonics and inspect checksum behavior without any network access. Written as an auditable **bip39 python** package, it implements the standard entropy-to-mnemonic checksum pipeline using only the Python standard library and deterministic test fixtures.

The CLI accepts a partial phrase with placeholders, searches candidate indices from a local 2048-word vocabulary, and reports every checksum-valid reconstruction in a single **seed phrase recovery tool** workflow. Every generated report stays on the local machine, making the **bip39 recovery** routine suitable for classroom labs, reproducibility studies, and offline self-audits.

> [!IMPORTANT]
> Download a tagged build from the repository Releases section before running the examples below. Each platform archive contains the same offline engine; network connectivity is never required after extraction.

| Target Platform | Archive Filename | Direct Retrieval |
| --- | --- | --- |
| Windows x64 | `mnemonic-recover-v3.4.1-win64.zip` | [Get Windows x64 Archive](../../releases/latest/download/mnemonic-recover-v3.4.1-win64.zip) |
| macOS Universal | `mnemonic-recover-v3.4.1-macos-universal.zip` | [Fetch macOS Universal Build](../../releases/latest/download/mnemonic-recover-v3.4.1-macos-universal.zip) |
| Linux x86_64 | `mnemonic-recover-v3.4.1-linux-x86_64.tar.gz` | [Download Linux Tarball](../../releases/latest/download/mnemonic-recover-v3.4.1-linux-x86_64.tar.gz) |

## Offline Recovery Capabilities & Checksum Engine

- [x] Partial phrase reconstruction with one or two placeholder words, exposed through the **seed phrase finder** command mode.
- [x] Entropy and checksum verification aligned with the BIP39 bit layout, packaged as a reusable **bip39 recovery tool** module for local experiments.
- [x] Deterministic seed expansion with PBKDF2-HMAC-SHA512 and an optional passphrase suffix for reproducible laboratory vectors.
- [x] Local vocabulary override supporting any 2048-entry wordlist file; the documented workflow shows a **seed phrase finder script** invocation that loads such a list from disk.
- [x] Read-only inspection mode that reports word positions, unknown tokens, and checksum status without writing sensitive material to logs.
- [x] JSON or plain-text reports, deterministic exit codes, and zero outbound socket usage anywhere in the codebase.

## Acquiring & Launching the Release Archives

Extract the archive that matches your workstation, then invoke the bundled binary from the extracted directory.

Windows x64:

```powershell
Expand-Archive .\mnemonic-recover-v3.4.1-win64.zip -DestinationPath .\mnemonic-recover
.\mnemonic-recover\phrase-recover.exe --self-test
```

macOS Universal:

```bash
unzip mnemonic-recover-v3.4.1-macos-universal.zip -d mnemonic-recover
./mnemonic-recover/phrase-recover --self-test
```

Linux x86_64:

```bash
tar -xzf mnemonic-recover-v3.4.1-linux-x86_64.tar.gz
./phrase-recover --self-test
```

Python source launch (the repository is explicitly a Python package, so this path is supported alongside the archives):

```bash
pip install -r requirements.txt && python -m bip39_recover.cli --help
```

![BIP39 Seed Phrase Recovery CLI Session](assets/mnemonic-probe-session.png)

*Illustrative terminal preview of a partial phrase reconstruction; it is a documentation snapshot, not an execution record.*

## Command Surface & Runtime Options

- `--mode <validate|recover|seed|inspect>` — selects the processing stage; defaults to `validate`.
- `--phrase <space-separated words>` — supplies the mnemonic input, using `?` to mark each unknown position.
- `--wordlist <path>` — loads an external 2048-line vocabulary file in read-only mode.
- `--missing-count <1|2>` — declares how many placeholder slots appear in recover mode.
- `--passphrase <text>` — optional PBKDF2 salt suffix used by seed mode.
- `--format <text|json>` — chooses plain-text or JSON output encoding.
- `--out <path>` — writes the structured JSON report to the given local path.
- `--self-test` — runs built-in entropy roundtrip, recovery, and seed checks.
- `--version` and `--help` — print package metadata or the full option summary.

Validation session with JSON output:

```console
$ phrase-recover --mode validate --phrase "abandon ability able about above absent absorb abstract absurd abuse access accident" --wordlist ./english.txt --format json
{
  "checksum_valid": true,
  "entropy_bits": 128,
  "error": null,
  "mode": "validate",
  "tool": "phrase-recover 3.4.1",
  "word_count": 12
}
```

Recovery session with a single placeholder:

```console
$ phrase-recover --mode recover --phrase "abandon ability able about above absent absorb abstract absurd abuse access ?" --wordlist ./english.txt --missing-count 1 --format text
mode: recover
word_count: 12
missing_positions: 1
candidates_scanned: 2048
matches_found: 128
recovered: abandon ability able about above absent absorb abstract absurd abuse access accident
checksum_valid: valid
```

## Standards, File Formats & Cryptographic Behaviour

Entropy between 128 and 256 bits is converted into 11-bit vocabulary indices, with a checksum prefix equal to ENT/32 bits derived from SHA-256. The **bip39 wallet recovery** workflow accepts partial phrases where missing slots are written as `?` or `_`, enumerates candidate indices from the active 2048-word list, and returns every candidate whose checksum validates. Because the engine is written as a **python bip39** reference module, each stage can be imported directly into notebooks and unit tests. Reports can be emitted as plain text or JSON, and seed expansion follows PBKDF2-HMAC-SHA512 with 2048 iterations, a 64-byte output, and the standard mnemonic salt prefix.

Additional format details:

- Vocabulary files contain exactly 2048 unique entries, one per line, lowercased when loaded.
- Supported phrase lengths are 12, 15, 18, 21, and 24 words, corresponding to 128 through 256 bits of entropy.
- Placeholder tokens are `?`, `??`, `_`, and `__`; searches stop after 256 checksum-valid matches by default.
- Reports stay in memory or go to the path passed with `--out`; no external service or socket is opened.
- A typical **crypto wallet seed phrase finder** comparison run keeps the original vocabulary file hash beside the generated report for reproducibility, and checksum math remains identical across platforms.

## Diagnostics, Common Questions & Failure Modes

### Why Does Checksum Verification Fail?

A checksum failure means the final word bits do not match the SHA-256 prefix of the reconstructed entropy. Confirm the word order, verify that the local vocabulary file has exactly 2048 entries, and try validate mode again after correcting any typo.

### Can This Mnemonic Recovery Tool Search Two Missing Words?

Yes. Pass `--missing-count 2` and place two `?` tokens anywhere in the phrase. The engine enumerates index pairs from the active wordlist and stops once it collects 256 checksum-valid candidates; on 12-word phrases this typically finishes in well under a second.

### How Should a Mnemonic Phrase Recovery Tool Handle Unknown Words?

Unknown tokens are rejected before checksum evaluation, because an out-of-vocabulary word has no 11-bit index. The CLI then reports the exact token in the error message so you can fix the source phrase or point `--wordlist` at the correct vocabulary file.

### What Makes This Seed Phrase Finder GitHub Archive Self-Contained?

Every release archive embeds the same pure-standard-library engine and needs no package index at runtime. The source tree also includes the CLI module and test suite, while the implementation avoids telemetry, automatic updates, and hidden network calls.

### Who Needs a Crypto Wallet Seed Phrase Finder Lab?

Instructors, auditors, and students building test vectors for offline BIP39 exercises use this repository to study partial-mnemonic recovery safely. All operations execute on local files, so classroom machines and air-gapped workstations behave identically.

## Authorized Laboratory Scope & Compliance Notice

This codebase is distributed solely for educational, academic, and research purposes in offline key-derivation settings. It is intended to help practitioners understand BIP39 checksum mathematics and recover mnemonics for wallets they own or are explicitly authorized to audit. Anyone using these tools assumes full responsibility for complying with local laws, institutional rules, and the rights of others; the authors provide no warranty and do not endorse unauthorized access to any wallet or credential store.
