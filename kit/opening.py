#!/usr/bin/env python3
"""KIT24 (copied from kit22/opening.py and changed: shares carry a version `v`, and rebuild reads each version apart, so members
can be added later by a new share version of the same master key; stage keys for the two-stage silence). KIT22 was: three ways every awaiting group opens (standard library only; kit21's files unchanged; this file adds).

Each group g of awaiting modules has one group key K_g = HMAC-SHA256(M, "rsos-group|" + g), from one master key M made
at genesis on the owner's PC. Each module's salt is HMAC-SHA256(K_g, g + "|" + index), so the group key opens every
module of its group, and a module's own salt opens that module alone. The group's modules also travel as one bundle,
encrypted with K_g (SHAKE-256 key stream, HMAC-SHA256 tag), so whoever comes to hold K_g holds the modules too.

1. Strategic: whoever holds M (the owner, then the continuation) opens a module, a group or everything, when decided,
   by publishing an open letter (module + salt), a group key, or M itself.
2. Together: M = S xor P xor D xor A. S is split 4-of-10 (Shamir, over the prime 2^521 - 1); P is held by every person
   member, D by every device member, A by every agent member. Any 4 members with at least one person, one device and
   one agent among them rebuild M; agents only, devices only, people only, or any 3, do not.
3. By anyone, alone, with nothing: K_g is time-locked (Rivest, Shamir, Wagner 1996). The first block carries n, t_g and
   C_g = K_g xor SHA-256(2^(2^t_g) mod n). Whoever does t_g squarings modulo n, in sequence, recovers K_g: no key, no
   share, no person, no salt file is needed. The groups are staged on one n: the longer locks continue from the shorter.
   Delays are computing steps, not years; a faster solver, or a future way to factor n, opens them sooner.
"""
import hashlib, hmac, json, os, secrets

# ---------------- keys and salts ----------------
def group_key(M, g): return hmac.new(M, b"rsos-group|" + g.encode(), hashlib.sha256).digest()
STAGE_OF = {"record": 1, "lineage": 1, "core": 1, "engines": 2, "structure": 2, "C": 2}
def stage_key(M, stage): return hmac.new(M, b"rsos-stage|" + str(stage).encode(), hashlib.sha256).digest()
def gkey(M, g):
    """KIT24: a group's key comes from its stage's key, so each silence stage opens only its own groups."""
    return group_key(stage_key(M, STAGE_OF[g]), g)
def salt_of(Kg, g, i): return hmac.new(Kg, (g + "|" + str(i)).encode(), hashlib.sha256).hexdigest()
def check_of(b): return hashlib.sha256(b"rsos-check|" + b).hexdigest()

# ---------------- bundles: a group's modules encrypted with its key ----------------
BLOCK = 1 << 20
def _xor(data, Kg, nonce):
    out = bytearray()
    for i in range(0, len(data), BLOCK):
        c = data[i:i + BLOCK]; ks = hashlib.shake_256(Kg + nonce + (i // BLOCK).to_bytes(8, "big")).digest(len(c))
        out += (int.from_bytes(c, "big") ^ int.from_bytes(ks, "big")).to_bytes(len(c), "big")
    return bytes(out)
def seal_bundle(plain, Kg):
    nonce = secrets.token_bytes(16); ct = _xor(plain, Kg, nonce)
    return b"RSOSB1" + nonce + hmac.new(Kg, nonce + ct, hashlib.sha256).digest() + ct
def open_bundle(blob, Kg):
    if blob[:6] != b"RSOSB1": raise ValueError("not a bundle")
    nonce, tag, ct = blob[6:22], blob[22:54], blob[54:]
    if not hmac.compare_digest(tag, hmac.new(Kg, nonce + ct, hashlib.sha256).digest()): raise ValueError("this key does not open this bundle")
    return _xor(ct, Kg, nonce)
PART = 45 << 20
def write_parts(outdir, g, blob):
    names = []
    for k in range(0, max(len(blob), 1), PART):
        nm = f"bundle_{g}.{k // PART:03d}.bin"; open(os.path.join(outdir, nm), "wb").write(blob[k:k + PART]); names.append(nm)
    return names
def read_parts(outdir, names): return b"".join(open(os.path.join(outdir, n), "rb").read() for n in names)

# ---------------- together: Shamir over 2^521 - 1, combined with one key per kind ----------------
P521 = (1 << 521) - 1
KINDS = ("person", "device", "agent")
def _poly(coefs, x): return sum(c * pow(x, i, P521) for i, c in enumerate(coefs)) % P521
def split(secret, k, n):
    coefs = [int.from_bytes(secret, "big")] + [secrets.randbelow(P521) for _ in range(k - 1)]
    return [(x, _poly(coefs, x)) for x in range(1, n + 1)]
def combine(points):
    s = 0
    for i, (xi, yi) in enumerate(points):
        num = den = 1
        for j, (xj, _) in enumerate(points):
            if i != j: num = num * (-xj) % P521; den = den * (xi - xj) % P521
        s = (s + yi * num * pow(den, -1, P521)) % P521
    return s
def _x(*bs):
    out = bytes(32)
    for b in bs: out = bytes(a ^ c for a, c in zip(out, b))
    return out
def deal(M, members, k, v=1):
    """members: [(kind, key_id)]. Returns one share per member (in member order) and the public part."""
    kk = {kd: secrets.token_bytes(32) for kd in KINDS}
    S = _x(M, *(kk[kd] for kd in KINDS)); pts = split(S, k, len(members))
    shares = [{"member": mid, "kind": kd, "x": x, "y": format(y, "x"), "kind_key": kk[kd].hex(), "v": v} for (kd, mid), (x, y) in zip(members, pts)]
    return shares, {"scheme": "M = S xor P xor D xor A; S split by Shamir over 2^521-1", "threshold": k, "members": len(members),
                    "kinds_required": list(KINDS), "check": check_of(M)}
def rebuild(shares, public):
    """Any shares; returns M or None. Each share version is read apart: >= threshold distinct points and one kind key of each kind."""
    for v in sorted({s.get("v", 1) for s in shares}):
        group = [s for s in shares if s.get("v", 1) == v]
        pts = {s["x"]: int(s["y"], 16) for s in group}; kk = {s["kind"]: bytes.fromhex(s["kind_key"]) for s in group}
        if len(pts) < public["threshold"] or any(kd not in kk for kd in public["kinds_required"]): continue
        S = combine(sorted(pts.items())[:public["threshold"]])
        if S >= 1 << 256: continue
        M = _x(S.to_bytes(32, "big"), *(kk[kd] for kd in public["kinds_required"]))
        if check_of(M) == public["check"]: return M
    return None

# ---------------- by anyone: RSW time-lock ----------------
_SMALL = [p for p in range(3, 2000, 2) if all(p % q for q in range(3, int(p ** .5) + 1, 2))]
def _probable_prime(n, rounds=40):
    if n < 2: return False
    for p in _SMALL:
        if n % p == 0: return n == p
    d, r = n - 1, 0
    while d % 2 == 0: d //= 2; r += 1
    for _ in range(rounds):
        a = 2 + secrets.randbelow(n - 3); x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
def _prime(bits):
    while True:
        c = secrets.randbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if _probable_prime(c): return c
def modulus(bits=2048):
    while True:
        p, q = _prime(bits // 2), _prime(bits // 2)
        if p != q and (p * q).bit_length() == bits: return p * q, (p - 1) * (q - 1)
def lock(n, phi, t, Kg):
    """Made fast by the one who knows phi; phi is discarded right after."""
    b = pow(2, pow(2, t, phi), n)
    return (int.from_bytes(Kg, "big") ^ int.from_bytes(hashlib.sha256(b.to_bytes((n.bit_length() + 7) // 8, "big")).digest(), "big")).to_bytes(32, "big").hex()
def solve(n, t, C, start=(0, 2)):
    """Anyone: t squarings in sequence. start=(t0, value) continues from an earlier solved stage on the same n."""
    t0, x = start
    for _ in range(t - t0): x = x * x % n
    K = (int.from_bytes(bytes.fromhex(C), "big") ^ int.from_bytes(hashlib.sha256(x.to_bytes((n.bit_length() + 7) // 8, "big")).digest(), "big")).to_bytes(32, "big")
    return K, (t, x)
def rate(seconds=1.0, bits=2048):
    import time
    n = secrets.randbits(bits) | 1 | (1 << (bits - 1)); x, c, s = 2, 0, time.time()
    while time.time() - s < seconds:
        for _ in range(1000): x = x * x % n
        c += 1000
    return int(c / (time.time() - s))
