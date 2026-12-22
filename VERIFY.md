# VERIFY: every check, one command each

You need Python 3 (standard library only). Optional: Node.js for the JavaScript reader, a C compiler for the device kernel, and
the OpenTimestamps client (`pip install opentimestamps-client`) for the Bitcoin proofs. Run everything from the top of this
repository, or of any copy of it. On Windows, run the commands in Git Bash, which comes with Git for Windows and has
`sha256sum` and `ssh-keygen`; in PowerShell, `<` does not work, so wrap such a line as `cmd /c "…"`.

`ots verify` checks a proof against a Bitcoin node of your own. Without one, use `ots --no-bitcoin verify` instead: it
prints the block height and the merkle root the proof leads to, and any public block explorer shows whether that block
has that merkle root (for example `https://blockstream.info/api/block-height/<height>` gives the block's hash, and
`https://blockstream.info/api/block/<hash>` its `merkle_root` and `timestamp`).

## 1. The release is what was published
First download the release assets (the 10 pieces and the evidence zip) into a folder `assets/` beside this file. Then:
```
sha256sum -c SHA256SUMS
ssh-keygen -Y check-novalidate -n file -s SHA256SUMS.sig < SHA256SUMS
ssh-keygen -lf release/signer_rsos_release.pub
ots verify SHA256SUMS.ots
```
The first prints OK for every file (on macOS: `shasum -a 256 -c SHA256SUMS`). The second prints `Good "file" signature`
with a key fingerprint, and the third prints the same fingerprint,
`SHA256:YUe8VdbFPOk+dJSZD1JwbhFLI3eWevnEAZ0PHJ1MFNQ` ("R. A. Elu release key", made on 22 December 2026 to sign this
release). The last shows the Bitcoin block that holds the fingerprint of the list, with its date.

The evidence package of 8 December 2026 keeps its own signature, made that day with a different key, "R. A. Elu evidence
key". The release carries it unchanged:
```
ssh-keygen -Y check-novalidate -n file -s evidence/RSOS_SEALED_PREDICTIONS_EVIDENCE_2026-12-08.zip.sig < assets/RSOS_SEALED_PREDICTIONS_EVIDENCE_2026-12-08.zip
ssh-keygen -lf evidence/signer_rsos_evidence.pub
ots verify -f assets/RSOS_SEALED_PREDICTIONS_EVIDENCE_2026-12-08.zip evidence/RSOS_SEALED_PREDICTIONS_EVIDENCE_2026-12-08.zip.ots
```
`Good "file" signature`, the same fingerprint twice (`SHA256:njNF8s6TH9B9r3HWYos/6zESaFeTp496PAIgLINY71w`), and Bitcoin
blocks of 8 December 2026.

## 2. The seed
```
python kit/read_seed_from_text.py genesis/genesis_letter.json
ots verify genesis/genesis_letter.json.ots
```
`seed letter: VALID`, `examples computed as stated: 19/19`, and the Bitcoin block of 19 December 2026.
The reader is written from `SPEC.md` alone and imports nothing from the kit.

## 3. Every letter, in three languages
```
python kit/read_seed_from_text.py genesis/cosign.jsonl
node kit/reader.js genesis/cosign.jsonl
```
One verdict per letter, the same in each. The device kernel checks every letter's identity in C (on Windows, in Git
Bash with a C compiler):
```
gcc -O2 -o seedk kit/seedk.c
for f in genesis/*.jsonl work1/letters.jsonl; do ./seedk forward.txt < $f; done
```
`VALID-ID` for each of the 119 letters: the genesis's 9 besides the seed (whose file is laid out for reading; §2 checks it)
and the 110 of WORK1.

## 4. From the quark alone
In an empty folder, with only `quark/genesis_quark.json`:
```
python -c "import json;q=json.load(open('genesis_quark.json'));[open(n,'w',encoding='utf-8',newline='').write(t) for n,t in q['carried'].items()];open('seed.json','w').write(json.dumps(q['seed']))"
python read_seed_from_text.py seed.json
```
The readers come back from the quark's own text, and the seed reads VALID, 19/19.

## 5. The whole public folder from any 4 of the 10 pieces
Copy any 4 pieces (`piece_NNN.bin`, from `assets/` or any copy) into `genesis/pieces/`, then:
```
python -c "import sys,json,os;sys.path.insert(0,'kit');import carry as C,seedc as S;m=S.from_lines(open('genesis/carry.jsonl').read())[0]['content'];h={int(f[6:9]):open('genesis/pieces/'+f,'rb').read() for f in os.listdir('genesis/pieces')};w=C.regrow(m,h);fs=C.unpack(w);os.makedirs('regrown',exist_ok=True);[open('regrown/'+n,'wb').write(b) for n,b in fs.items()];print(len(fs),'files regrown')"
```
A changed piece is set aside by its hash. With fewer than 4 good pieces, nothing regrows.

## 6. Any letter of the genesis belongs, by its path to the root
`kit/quark.py` gives `levels`, `path` and `on_path`: a letter's key, its path and the root in `quark/genesis_root.txt` prove
that it belongs. A changed letter never does.

## 7. The network's first live letters
```
python work1/check_work1.py
```
Every WORK1 `state` letter reads VALID with the kit's reader, and each round letter's state is the sha256 of the round file
it names, which is in `work1/rounds/`. It prints the rounds covered on each server.
