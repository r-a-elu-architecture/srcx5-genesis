# SRC-X.5 genesis

This repository is the genesis of the SRC-X.5 network, published once and never changed.

**The genesis is not this repository.** It is whatever matches the fingerprints below, which are anchored in Bitcoin. Check any
copy yourself, from anywhere: this one, a mirror, a printout, a stick. A copy that matches is the genesis. A copy that doesn't
match is not, including this one if it were ever changed.

| | Fingerprint |
|---|---|
| Seed letter (the genesis id) | `sha256:9bae84124735bf810f1ecbf1c9172272b00b4dc9a7c938c967320e6def6c36bc` |
| Root of the genesis's 10 letters | see `quark/genesis_root.txt` |
| This release, every file | `SHA256SUMS` (signed with the release key `SHA256:YUe8VdbF…`, and stamped in Bitcoin) |

## What it is
A network of **letters**. Each letter is a small JSON text that names itself by its own hash, is signed by its writer, and
traces to one seed. Anyone can read every letter with the rules in `SPEC.md` alone. Anyone can write letters. Anyone can
start a family of their own from a seed of their own.

The genesis seed was made on 19 December 2026 at 17:11 UTC and co-signed by a second key. It shows the roots and counts of
everything it seals (2,339 modules in 6 groups, about 206 MB) and the rules by which that sealed content opens. Each seed sets its own rules; the genesis chose these:
- **by its author,** step by step;
- **by members together:** 3 of 5, among them a person, a device and an agent;
- **through silence:** when no heartbeat comes from the author's key for 12 periods (one period = 2,629,746 s), the
  members release the first stage, and after 24 periods the second. Another seed can set any number of members, any
  threshold, and any period: one month, two, five, six, twelve or another.

Nothing in it depends on one person, one machine, one company or one address.

## What is here
| Path | What |
|---|---|
| `SPEC.md` | how to read every letter: the guide inside the seed letter, byte for byte (CC0) |
| `quark/genesis_quark.json` | **the genesis quark** (46,060 bytes): the seed letter, the root of the genesis's 10 letters, and the readers themselves as text. From this one file, anyone rebuilds the readers and checks the seed and any letter or piece |
| `quark/genesis_quark_white.json` | the white quark (380 bytes): the seed id, the root and the readers' fingerprints, for anyone who already holds the kit |
| `quark/genesis_root.txt` | the root alone (32 bytes, written as 64 hex characters), for anyone who already holds the seed |
| `kit/` | the reading kit: 20 files, standard library only (Python, JavaScript, C). Reads and verifies every letter, gives one fingerprint of what is seen, regrows the public folder from pieces, and starts a family of one's own. `MANIFEST.sha256` lists them |
| `work1/` | the network's first live letters: the WORK1 `state` letters and the hourly round files they name, with `check_work1.py` |
| `genesis/` | the seed letter (which names the members) with its Bitcoin proof, the co-signature, the carry index, the sealed groups awaiting opening, and the first heartbeat |
| release assets | the 10 pieces (any 4 regrow the whole public folder, byte for byte) and the evidence package of 8 December 2026 |
| `evidence/` | the evidence package's signature, its Bitcoin proof and its signer key (the evidence key of 8 December 2026) |
| `release/` | the public key that signs this release's `SHA256SUMS` (the release key, made on 22 December 2026) |
| `figures/` | the paper's nine figures, drawn from the sealed results |
| `WHITEPAPER.pdf`, `WHITEPAPER.md` | the paper: method, every sealed test, how to check it, what is not yet shown (the PDF is made from the Markdown) |
| `RELEASE_NOTE.md` | what this release contains, what it does not, and the glossary |
| `VERIFY.md` | every check, one command each |
| `TO_ANY_READER.md` | for whoever finds these files, at any time: how to start from nothing |

## Check it
See `VERIFY.md`. The short version, with Python 3 and nothing else:
```
python kit/read_seed_from_text.py genesis/genesis_letter.json
```
It prints `seed letter: VALID` and `examples computed as stated: 19/19`.

## Licence
- The papers (`WHITEPAPER.pdf`, `WHITEPAPER.md`): CC BY 4.0, as all earlier papers of this work
  (https://creativecommons.org/licenses/by/4.0/legalcode).
- The seed's guide, the examples and all data: CC0 1.0 (`LICENSE-CC0-1.0`).
- Code: Apache 2.0 (`LICENSE-APACHE-2.0`), which also grants a patent licence.

Publishing this makes it prior art for everyone.

## Permanence
This repository is archived after release: read-only, never updated. Copies of the same bytes are kept by independent carriers
(listed in `RELEASE_NOTE.md`). Anything new grows elsewhere, as letters that trace to this seed.
