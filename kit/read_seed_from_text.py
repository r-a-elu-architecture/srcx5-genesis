#!/usr/bin/env python3
"""A reader built only from the seed's guide (points 1-8, 14), standard library only, no import from the kit.
Usage: read_seed_from_text.py SEED.json   -> computes every example in the seed and compares with its stated verdict
       read_seed_from_text.py FILE.jsonl  -> one verdict per letter"""
import base64, hashlib, json, re, sys
# Ed25519 verification, RFC 8032 (point 4)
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
def ed_ok(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64: return False
    A, R = dec(pub), dec(sig[:32]); s = int.from_bytes(sig[32:], "little")
    if A is None or R is None or s >= q: return False
    O = (0, 1, 1, 0)
    if eq(A, O) or not eq(mul(q, A), O): return False      # point 4: a whole identity only
    h = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % q
    return eq(mul(s, G), add(R, mul(h, A)))


SAFE = 2 ** 53 - 1
def cb(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")   # point 1
class Num(str): pass
class Obj(list): pass
NUM = re.compile(r"^-?(0|[1-9][0-9]*)$")
def parse(text):                                                                                                          # point 1 on the text
    try: raw = json.loads(text, object_pairs_hook=Obj, parse_int=Num, parse_float=Num, parse_constant=Num)
    except Exception: return None, ""
    def w(o, p):
        if isinstance(o, Num): return (int(o), None) if NUM.match(o) and o != "-0" and abs(int(o)) <= SAFE else (None, p)
        if isinstance(o, str):
            try: o.encode("utf-8"); return str(o), None
            except UnicodeEncodeError: return None, p
        if isinstance(o, Obj):
            d = {}
            for k, v in o:
                kp = f"{p}.{k}" if p else k
                try: k.encode("utf-8")
                except UnicodeEncodeError: return None, kp
                if k in d: return None, kp
                x, f = w(v, kp)
                if f is not None: return None, f
                d[k] = x
            return d, None
        if isinstance(o, list):
            out = []
            for i, v in enumerate(o):
                x, f = w(v, f"{p}[{i}]")
                if f is not None: return None, f
                out.append(x)
            return out, None
        return o, None
    return w(raw, "")
H = {"sha256": lambda b: hashlib.sha256(b).hexdigest(), "sha3-256": lambda b: hashlib.sha3_256(b).hexdigest(),
     "blake2b-256": lambda b: hashlib.blake2b(b, digest_size=32).hexdigest()}                                            # point 3
ID = re.compile(r"^(sha256|sha3-256|blake2b-256):[0-9a-f]{64}$"); NM = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
def sha(b): return hashlib.sha256(b).hexdigest()
def b64s(s, n):                                                                                                           # point 4
    if not isinstance(s, str) or len(s) % 4 or not re.match(r"^[A-Za-z0-9_-]*={0,2}$", s): return None
    try: b = base64.urlsafe_b64decode(s)
    except Exception: return None
    return b if len(b) == n and base64.urlsafe_b64encode(b).decode() == s else None
def ed(pub, msg, sig):
    P, S = b64s(pub, 32), b64s(sig, 64)
    return bool(P and S) and ed_ok(P, msg, S)
def capsule(r):                                                                                                           # point 8
    if r.get("hash") != sha(cb({k: v for k, v in r.items() if k != "hash"})): return "FAULT hash"
    if ("pub" in r or "sig" in r) and not ed(r.get("pub"), cb({k: r[k] for k in ("kind", "body") if k in r}), r.get("sig")): return "FAULT signature.sig"
    return "EARLIER FORM capsule"
def srcx5(r):
    if r.get("srcx5") != "0.1": v = r.get("srcx5"); return "AWAITING READER srcx5/" + (v if isinstance(v, str) else cb(v).decode())
    if r.get("id") != sha(cb({k: v for k, v in r.items() if k != "id"})): return "FAULT id"
    try:
        s = r["signature"]
        ok = s["alg"] == "ed25519" and sha(s["pub"].encode())[:16] == s["agent"] and ed(s["pub"], cb({k: v for k, v in r.items() if k not in ("id", "signature")}), s["sig"])
    except Exception: ok = False
    return "EARLIER FORM srcx5/0.1" if ok else "FAULT signature.sig"
def verdict(text):                                                                                                        # point 7
    L, f = parse(text)
    if f is not None: return "FAULT" if f == "" else "FAULT " + f
    if not isinstance(L, dict): return "FAULT"
    if "srcx5" in L: return srcx5(L)
    if "hash" in L and "seed" not in L: return capsule(L)
    i = L.get("id")
    if not (isinstance(i, str) and ID.match(i)) or i != i.split(":")[0] + ":" + H[i.split(":")[0]](cb({k: v for k, v in L.items() if k != "id"})): return "FAULT id"
    if "seed" in L and L["seed"] != "rsos-seed/1": return "LATER FORM " + (L["seed"] if isinstance(L["seed"], str) else cb(L["seed"]).decode())
    d = sorted(set(L) ^ {"seed", "trace", "content", "signature", "id"})
    if d: return "FAULT " + d[0]
    t = L["trace"]
    if not (isinstance(t, list) and all(isinstance(r, dict) and isinstance(r.get("type"), str) and NM.match(r["type"]) and isinstance(r.get("target"), str) and ID.match(r["target"]) for r in t)): return "FAULT trace"
    n = sum(1 for r in t if r["type"] == "seed"); is_seed = isinstance(L["content"], dict) and L["content"].get("kind") == "seed"
    if not (n == 1 or (n == 0 and is_seed)): return "FAULT trace"
    if not isinstance(L["content"], dict): return "FAULT content"
    s = L["signature"]
    if not (isinstance(s, dict) and set(s) == {"alg", "pub", "sig"} and all(isinstance(s[k], str) for k in s) and NM.match(s["alg"])): return "FAULT signature"
    if s["alg"] != "ed25519": return "AWAITING READER " + s["alg"]
    return "VALID" if ed(s["pub"], cb({k: v for k, v in L.items() if k not in ("id", "signature")}), s["sig"]) else "FAULT signature.sig"
if __name__ == "__main__":
    path = sys.argv[1]
    if path.endswith(".jsonl"):
        for line in open(path, encoding="utf-8"):
            if line.strip(): print(verdict(line.rstrip("\r\n")))
    else:
        text = open(path, encoding="utf-8").read(); v = verdict(text); print("seed letter:", v)
        g = json.loads(text); ex = g.get("content", {}).get("examples", []); good = sum(verdict(e["text"]) == e["verdict"] for e in ex)
        print(f"examples computed as stated: {good}/{len(ex)}")
        sys.exit(0 if v == "VALID" and good == len(ex) and ex else 1)
