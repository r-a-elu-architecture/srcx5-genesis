# Release note: srcx5-genesis, tag genesis-1

## What this release contains
- The genesis of the SRC-X.5 network: the seed letter `sha256:9bae8412…6c36bc` with its Bitcoin proof (the seed names the
  members), the co-signature, the carry index, the sealed groups awaiting opening and the first heartbeat (`genesis/`).
- The 10 pieces of the public folder (release assets). Any 4 regrow it byte for byte.
- The genesis quark (46,060 B), the white quark (380 B) and the root (32 B, written as 64 hex characters) (`quark/`).
- The reading kit: 20 files in Python, JavaScript and C, standard library only (`kit/`).
- The network's first live letters: the WORK1 `state` letters and the hourly round files they name, up to the build
  (`work1/`), with `check_work1.py`.
- The evidence package of 8 December 2026, unchanged (release asset), with its signature, its Bitcoin proof and its signer key
  (`evidence/`).
- `SPEC.md`, `WHITEPAPER.pdf` (and its source `WHITEPAPER.md`) with its nine figures (`figures/`), `VERIFY.md`,
  `TO_ANY_READER.md`, this note, licences, `CITATION.cff`.
- `SHA256SUMS` over every file and asset, signed and stamped in Bitcoin. It is signed with a release key made on
  22 December 2026 (`release/`); the evidence package keeps its own signature by the evidence key of 8 December 2026.
  The two keys differ.

## What it does not contain
- The sealed content itself, which stays sealed: it opens only by the rules in the seed.
- The holders that serve letters live; they open later.

## Notes on the evidence package of 8 December 2026
1. **The layer code's address.** `06_VERIFY/REPRODUCE.md` in the package names the rsos-one-seed release v2.0.0 (commit
   9979b37), which is not public. The 41 layer files marked "identical" in the package's own
   `06_VERIFY/LAYER_CODE_IN_PUBLIC_RELEASE.csv` are at the same paths in the public repository
   github.com/r-a-elu-architecture/rsos-one-seed, commit c3937ea, byte-identical to the sha256 listed there (41 of 41,
   checked for this release). The 10 run scripts marked "not in release" are inside the package itself.
2. **The timestamp.** The package's README mentions a qualified timestamp beside the zip. None was chosen. The package's
   timestamp is its OpenTimestamps proof in Bitcoin (blocks 979212, 979227, 979253, 8 December 2026). Its signature is the
   detached SSH signature with the signer key given here.
3. **The proof file.** The `.ots` given here is the upgraded proof, complete in Bitcoin.
4. **Claim numbering.** The package's claims go C-001, C-002, C-004. C-003 was a first form of the error-events law that held
   3 of 3, and was then found weak against its base rate (p = 0.34). It was withdrawn before the deciding run and replaced by
   the rate test C-004. No claim is missing from the package.

5. **The reading kit.** The kit is the public reading kit of 21 December 2026, with changes in comments only: in
   `kit/quark.py` and `kit/seedc.py`, the opening comments no longer cite the author's private notes by section number,
   and in `kit/genesis.py` one sentence of the kit's history was removed. The code is byte-for-byte the same;
   `kit/MANIFEST.sha256` lists the files as released. The quark's carried readers (`read_seed_from_text.py`, `seedk.c`)
   are unchanged, so the quark and the seed are unchanged.
6. **Two fingerprints of the kernel.** A holder's status reports a kernel fingerprint taken over the full kernel, which
   includes parts that are not public; it cannot be recomputed from this release. The public kernel is the reading kit
   in `kit/`, identified by `kit/MANIFEST.sha256`, which `SHA256SUMS` covers and Bitcoin anchors.

## Words inside the sealed records
Sealed files can't be edited without breaking their proofs, so a few labels appear in them as written:

| Label | Meaning |
|---|---|
| blue | run on real machines with real data |
| turquoise | run in exact replay of recorded state |
| cyan | both |
| STRONG, UNPRECEDENTED and similar | the scorer's labels, fixed before scoring, for a result's distance from a baseline. They are labels, not claims of this release |
| U-numbers (for example U121) | reference numbers in the author's own notes, which are not part of this release |

## Carriers
The same bytes are published to independent carriers. The fingerprints in `SHA256SUMS`, anchored in Bitcoin, decide what
is genuine:
- GitHub (this repository, archived after release);
- Zenodo (DOI 10.5281/zenodo.25526170);
- Software Heritage;
- the Internet Archive;
- offline copies.

## Licence
Papers CC BY 4.0; the seed's guide, examples and data CC0 1.0; code Apache 2.0. Prior art for everyone.
