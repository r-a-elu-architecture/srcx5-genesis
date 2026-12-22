#!/usr/bin/env python3
"""KIT23: every holder carries the whole (standard library only).

The whole is the public part of the seed: the first block, its awaiting letters, every encrypted bundle and any letters
added later. It is cut into n pieces so that ANY k of them regrow the whole byte for byte (a Reed-Solomon erasure code over
GF(256) with a Cauchy matrix; the first k pieces are the whole itself, cut in k). A lost or damaged piece is regrown,
byte-identical, from any k others. A piece's damage is seen by its hash in the manifest, so a damaged piece is set aside and
regrown rather than trusted.

The manifest is small (a few hundred bytes for n = 10): the whole's root, the piece hashes, k, n and the length. The smallest
holder keeps only the manifest and still knows the whole: it checks every piece that comes back and knows which are missing.
A big holder keeps all n pieces (the whole alone); small holders keep one or a few (the whole in combination)."""
import hashlib, json

# ---------------- GF(256), polynomial 0x11d ----------------
EXP, LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x; LOG[_x] = _i; _x <<= 1
    if _x & 0x100: _x ^= 0x11d
for _i in range(255, 512): EXP[_i] = EXP[_i - 255]
def mul(a, b): return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]
def inv(a): return EXP[255 - LOG[a]]
TABLE = [bytes(mul(c, v) for v in range(256)) for c in range(256)]   # multiply a whole byte string by c with bytes.translate

def _xor(a, b): return (int.from_bytes(a, "big") ^ int.from_bytes(b, "big")).to_bytes(len(a), "big")
def _lin(coefs, shards):
    """sum over GF(256) of coef_i * shard_i, a whole shard at a time."""
    out = None
    for c, s in zip(coefs, shards):
        if c == 0: continue
        t = s if c == 1 else s.translate(TABLE[c])
        out = t if out is None else _xor(out, t)
    return out if out is not None else bytes(len(shards[0]))

def matrix(k, n):
    """Rows 0..k-1: identity (the pieces are the whole); rows k..n-1: Cauchy rows 1/(x_i + y_j), any k rows invertible."""
    if not 1 <= k <= n <= 256: raise ValueError("1 <= k <= n <= 256")
    rows = [[1 if i == j else 0 for j in range(k)] for i in range(k)]
    for i in range(n - k):
        x = k + i; rows.append([inv(x ^ j) for j in range(k)])
    return rows
def invert(m):
    k = len(m); a = [row[:] + [1 if i == j else 0 for j in range(k)] for i, row in enumerate(m)]
    for c in range(k):
        p = next(r for r in range(c, k) if a[r][c])
        a[c], a[p] = a[p], a[c]; iv = inv(a[c][c]); a[c] = [mul(v, iv) for v in a[c]]
        for r in range(k):
            if r != c and a[r][c]:
                f = a[r][c]; a[r] = [v ^ mul(f, w) for v, w in zip(a[r], a[c])]
    return [row[k:] for row in a]

def root_of(hashes):
    hs = list(hashes)
    while len(hs) > 1: hs = [hashlib.sha256((hs[i] + (hs[i + 1] if i + 1 < len(hs) else hs[i])).encode()).hexdigest() for i in range(0, len(hs), 2)]
    return hs[0]

def cut(whole, k, n):
    """-> (manifest, pieces). pieces[i] is bytes; any k of them regrow the whole."""
    size = -(-len(whole) // k) or 1; data = whole + bytes(size * k - len(whole))
    shards = [data[i * size:(i + 1) * size] for i in range(k)]; m = matrix(k, n)
    pieces = shards + [_lin(m[r], shards) for r in range(k, n)]
    hs = [hashlib.sha256(p).hexdigest() for p in pieces]
    man = {"kind": "carry", "whole_sha256": hashlib.sha256(whole).hexdigest(), "length": len(whole), "k": k, "n": n,
           "pieces": hs, "root": root_of(hs), "code": "Reed-Solomon over GF(256), polynomial 0x11d, systematic, Cauchy rows 1/((k+i) xor j)"}
    return man, pieces

def good(man, held):
    """held: {index: bytes}. Only pieces whose hash matches the manifest; damaged ones are set aside."""
    return {i: p for i, p in held.items() if 0 <= i < man["n"] and hashlib.sha256(p).hexdigest() == man["pieces"][i]}

def regrow(man, held):
    """Any k good pieces -> the whole, or None."""
    g = good(man, held); k = man["k"]
    if len(g) < k: return None
    idx = sorted(g)[:k]; m = matrix(k, man["n"]); sub = [m[i] for i in idx]; im = invert(sub)
    shards = [g[i] for i in idx]
    whole = b"".join(_lin(im[r], shards) for r in range(k))[:man["length"]]
    return whole if hashlib.sha256(whole).hexdigest() == man["whole_sha256"] else None

def repair(man, held):
    """Regrow every missing or damaged piece, byte-identical, from any k good ones."""
    w = regrow(man, held)
    if w is None: return None
    _, pieces = cut(w, man["k"], man["n"]); return dict(enumerate(pieces))

# ---------------- the whole as one byte string ----------------
def pack(files):
    """files: {name: bytes} -> one deterministic byte string."""
    names = sorted(files); head = json.dumps([[n, len(files[n])] for n in names], separators=(",", ":")).encode()
    return len(head).to_bytes(8, "big") + head + b"".join(files[n] for n in names)
def unpack(b):
    hl = int.from_bytes(b[:8], "big"); head = json.loads(b[8:8 + hl]); out, p = {}, 8 + hl
    for n, ln in head: out[n] = b[p:p + ln]; p += ln
    return out
