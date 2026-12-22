#!/usr/bin/env python3
"""Check one account proof with the standard library only (Ed25519 in pure Python, RFC 8032). Exit 0 = valid."""
import base64, hashlib, json, sys
p = 2 ** 255 - 19; q = 2 ** 252 + 27742317777372353535851937790883648493
d = -121665 * pow(121666, p - 2, p) % p; I = pow(2, (p - 1) // 4, p)
def add(P, Q):
    A, B = (P[1] - P[0]) * (Q[1] - Q[0]) % p, (P[1] + P[0]) * (Q[1] + Q[0]) % p
    C, D = 2 * P[3] * Q[3] * d % p, 2 * P[2] * Q[2] % p; E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % p, G * H % p, F * G % p, E * H % p)
def mul(s, P):
    R = (0, 1, 1, 0)
    while s: R = add(R, P) if s & 1 else R; P = add(P, P); s >>= 1
    return R
def rx(y, sign):
    x2 = (y * y - 1) * pow(d * y * y + 1, p - 2, p) % p
    if x2 == 0: return None if sign else 0
    x = pow(x2, (p + 3) // 8, p)
    if (x * x - x2) % p: x = x * I % p
    if (x * x - x2) % p: return None
    return p - x if (x & 1) != sign else x
gy = 4 * pow(5, p - 2, p) % p; G = (rx(gy, 0), gy, 1, rx(gy, 0) * gy % p)
def dec(s):
    y = int.from_bytes(s, "little"); sg = y >> 255; y &= (1 << 255) - 1
    if y >= p: return None
    x = rx(y, sg); return None if x is None else (x, y, 1, x * y % p)
def eq(P, Q): return (P[0] * Q[2] - Q[0] * P[2]) % p == 0 and (P[1] * Q[2] - Q[1] * P[2]) % p == 0
def verify(pub, msg, sig):
    A, R = dec(pub), dec(sig[:32]); s = int.from_bytes(sig[32:], "little")
    if A is None or R is None or s >= q: return False
    h = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % q
    return eq(mul(s, G), add(R, mul(h, A)))
H = lambda b: hashlib.sha256(b).hexdigest()
pr = json.load(open(sys.argv[1]))
signed = base64.b64decode(pr["signed_b64"])
if not verify(base64.urlsafe_b64decode(pr["pub"]), signed, base64.urlsafe_b64decode(pr["sig"])): print("INVALID: signature"); sys.exit(1)
root = json.loads(signed)["content"]["accounts_root"]
h = H(json.dumps(pr["account"], separators=(",", ":"), ensure_ascii=False).encode())
for sib, right in pr["path"]: h = H(((sib + h) if right else (h + sib)).encode())
if h != root: print("INVALID: account not in the settlement"); sys.exit(1)
print(f"VALID: {pr['account'][0]} holds {pr['account'][1]} at height {json.loads(signed)['content']['height']}")
