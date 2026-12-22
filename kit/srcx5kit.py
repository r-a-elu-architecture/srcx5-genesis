#!/usr/bin/env python3
"""SRC-X.5 kit v1: data in, a verified program out; run it anywhere; hold it; compose it; credit its builder;
prove every decision made with it. One file. Python 3.8+ only; uses `cryptography` when present, else the DNA capsule's pure-Python Ed25519 (same keys, same signatures). No numpy.

Every object the kit makes is a signed record in the form of protocol v0.1 section 2.3:
    {"srcx5": "0.1", "kind": ..., "body": ..., "signature": {alg, pub, sig, agent}, "id": H(canon(record without id))}
so any node or client that implements the protocol verifies it (sdk/rsos.py signed_reasons does, unchanged).

Calls
  learn(csv_text, target, me)     table in -> signed law record (a program), judged on rows it never saw
  run(law, row)                   evaluate a law program in the sandbox (no files, no network, step and size limits)
  hold / get                      store bytes by content address; get re-checks the hash
  compose(outer, inner, col, me)  put one law inside another -> a child law with both parents named
  policy(space, writers, me)      who may write which kinds in a space; policy_reasons checks it at the receiver
  use(law, rows, me)              a signed record that someone reused a law instead of searching
  credit(ledger)                  the search saved, credited to each law's builder; self-use, repeats, fakes earn 0
  decide(law, inputs, prev, me)   a decision made by a law, chained; replay() re-derives every output
  Ledger / check                  grow-only set of verified records; check(path) -> ALL PASS or the failing line
  work / Node                     a law as a srcx5 node work record; the node's own judge scores it (node4b API)
  seed / grow                     the whole ledger as one held object that regrows it, root checked
  from_expr / adopt               a law the node or a round landed, held and used offline (its search carried as declared)
  delta / rebuild / known_before  only novelty travels: law plus integer residuals, rebuilt exact; share known before arrival
  to_genome / holders             any blob (the kit itself, a seed) as genome1 chunk records; any n-1 of n holders regrow it
  shard / unshard                 any k of n holders regrow a blob (Reed-Solomon), storage n/k instead of copies
  proof / included                inclusion of any record in one root by a short path
  selftest                        a fixed workload's root, to compare across devices
  adapt(csv, target, me, held)    the cheapest route that meets the goal: held law, held form refitted, or search; the
                                  routes tried, their cost and error are in the record
"""
import base64, hashlib, json, math, os, sys

import urllib.request, zlib
try:
    if os.environ.get("SRCX5_PURE"): raise ImportError
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization
except ImportError:  # no install needed: the DNA capsule's own Ed25519 (RFC 8032, pure Python) is used instead
    Ed25519PrivateKey = None

# ---- Ed25519 in pure Python, copied unchanged from the DNA capsule (dnapub5/public/capsule.py) ----
_p = 2 ** 255 - 19
_q = 2 ** 252 + 27742317777372353535851937790883648493
def _inv(x): return pow(x, _p - 2, _p)
_d = -121665 * _inv(121666) % _p
_I = pow(2, (_p - 1) // 4, _p)
def _add(P, Q):
    A, B = (P[1] - P[0]) * (Q[1] - Q[0]) % _p, (P[1] + P[0]) * (Q[1] + Q[0]) % _p
    C, D = 2 * P[3] * Q[3] * _d % _p, 2 * P[2] * Q[2] % _p
    E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % _p, G * H % _p, F * G % _p, E * H % _p)
def _mul(s, P):
    Q = (0, 1, 1, 0)
    while s > 0:
        if s & 1: Q = _add(Q, P)
        P = _add(P, P); s >>= 1
    return Q
def _eq(P, Q): return (P[0] * Q[2] - Q[0] * P[2]) % _p == 0 and (P[1] * Q[2] - Q[1] * P[2]) % _p == 0
def _rx(y, sign):
    if y >= _p: return None
    x2 = (y * y - 1) * _inv(_d * y * y + 1) % _p
    if x2 == 0: return None if sign else 0
    x = pow(x2, (_p + 3) // 8, _p)
    if (x * x - x2) % _p: x = x * _I % _p
    if (x * x - x2) % _p: return None
    if (x & 1) != sign: x = _p - x
    return x
_gy = 4 * _inv(5) % _p; _gx = _rx(_gy, 0); _G = (_gx, _gy, 1, _gx * _gy % _p)
def _enc(P):
    zi = _inv(P[2]); x, y = P[0] * zi % _p, P[1] * zi % _p
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")
def _dec(s):
    y = int.from_bytes(s, "little"); sign = y >> 255; y &= (1 << 255) - 1
    x = _rx(y, sign)
    return None if x is None else (x, y, 1, x * y % _p)
def _expand(sk):
    h = hashlib.sha512(sk).digest(); a = int.from_bytes(h[:32], "little")
    return (a & ((1 << 254) - 8)) | (1 << 254), h[32:]
def _hq(b): return int.from_bytes(hashlib.sha512(b).digest(), "little") % _q
def ed_public(sk): return _enc(_mul(_expand(sk)[0], _G))
def ed_sign(sk, msg):
    a, pre = _expand(sk); A = _enc(_mul(a, _G)); r = _hq(pre + msg); R = _enc(_mul(r, _G))
    return R + int.to_bytes((r + _hq(R + A + msg) * a) % _q, 32, "little")
_WHOLE = {}
def _whole(pub, A):
    """A key is an identity only if it lies in the whole prime-order group (q·A = identity, A != identity)."""
    w = _WHOLE.get(pub)
    if w is None:
        O = (0, 1, 1, 0); w = not _eq(A, O) and _eq(_mul(_q, A), O)
        if len(_WHOLE) < 100000: _WHOLE[pub] = w
    return w
def ed_verify(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64: return False
    A, R = _dec(pub), _dec(sig[:32])
    if A is None or R is None: return False
    if not _whole(pub, A): return False
    s = int.from_bytes(sig[32:], "little")
    if s >= _q: return False
    return _eq(_mul(s, _G), _add(R, _mul(_hq(sig[:32] + pub + msg), A)))

VERSION, MAX_NODES, MAX_DEPTH, MAX_STEPS, MAX_RECORD = "0.1", 400, 24, 20000, 65536
KINDS = {"law", "use", "policy", "decision"}

def H(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
def b64(b): return base64.urlsafe_b64encode(b).decode()
def ident(pub): return H(pub.encode())[:16]

# ---------------- identity and the signed record (protocol v0.1 section 2.3) ----------------
class Me:
    """An identity is a 32-byte secret; the same secret gives the same key and the same signatures with or without `cryptography`."""
    def __init__(self, sk=None): self.sk = sk or os.urandom(32)
    @classmethod
    def from_seed(cls, text): return cls(hashlib.sha256(text.encode()).digest())
    @property
    def pub(self):
        if Ed25519PrivateKey: return b64(Ed25519PrivateKey.from_private_bytes(self.sk).public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))
        return b64(ed_public(self.sk))
    @property
    def id(self): return ident(self.pub)
    def sign(self, msg):
        if Ed25519PrivateKey: return b64(Ed25519PrivateKey.from_private_bytes(self.sk).sign(msg))
        return b64(ed_sign(self.sk, msg))
    def make(self, kind, body):
        rec = {"srcx5": VERSION, "kind": kind, "body": body}
        rec["signature"] = {"alg": "ed25519", "pub": self.pub, "agent": self.id, "sig": self.sign(canon(rec))}
        rec["id"] = H(canon(rec)); return rec

def _sig_ok(pub, sig, msg):
    try:
        P, S = base64.urlsafe_b64decode(pub), base64.urlsafe_b64decode(sig)
        if Ed25519PrivateKey: Ed25519PublicKey.from_public_bytes(P).verify(S, msg); return True
        return ed_verify(P, msg, S)
    except Exception: return False

def signed_reasons(rec):
    """Section 2.3 check, identical in meaning to sdk/rsos.py: empty list = verifies."""
    try:
        s = rec["signature"]
        if s.get("alg") != "ed25519" or ident(s["pub"]) != s["agent"]: return ["signature.agent is not the hash of its key"]
        body = {k: v for k, v in rec.items() if k not in ("id", "signature")}
        if not _sig_ok(s["pub"], s["sig"], canon(body)): return ["signature does not verify"]
        if rec["id"] != H(canon({k: v for k, v in rec.items() if k != "id"})): return ["id does not match content"]
        return []
    except Exception: return ["record unreadable"]

def author(rec): return rec["signature"]["agent"]

# ---------------- the sandbox: programs are data, evaluated by a closed interpreter ----------------
UNARY = {"neg": lambda a: -a, "sqrt": lambda a: math.sqrt(abs(a)), "log": lambda a: math.log(abs(a)) if a else 0.0,
         "exp": lambda a: math.exp(max(-700.0, min(700.0, a))), "sin": math.sin, "cos": math.cos, "abs": abs}
BINARY = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b,
          "/": lambda a, b: a / b if b else 0.0, "pow": lambda a, b: math.copysign(abs(a) ** b, a) if a else 0.0}

def program_reasons(p):
    """Static check before anything runs: only known operations, bounded size and depth."""
    n = [0]
    def walk(e, d):
        n[0] += 1
        if n[0] > MAX_NODES: raise ValueError("program too large")
        if d > MAX_DEPTH: raise ValueError("program too deep")
        if not isinstance(e, list) or not e or not isinstance(e[0], str): raise ValueError("malformed node")
        op = e[0]
        if op == "c":
            if len(e) != 2 or not isinstance(e[1], (int, float)) or isinstance(e[1], bool) or not math.isfinite(e[1]): raise ValueError("bad constant")
        elif op == "x":
            if len(e) != 2 or not isinstance(e[1], str): raise ValueError("bad variable")
        elif op in UNARY:
            if len(e) != 2: raise ValueError("arity")
            walk(e[1], d + 1)
        elif op in BINARY:
            if len(e) != 3: raise ValueError("arity")
            walk(e[1], d + 1); walk(e[2], d + 1)
        else: raise ValueError("unknown operation " + op[:20])
    try: walk(p, 0); return []
    except (ValueError, RecursionError) as ex: return [str(ex)]

def run(law, row):
    """Evaluate a law (record or bare program) on one row (dict). Raises ValueError if the program is refused."""
    p = law["body"]["program"] if isinstance(law, dict) else law
    why = program_reasons(p)
    if why: raise ValueError(why[0])
    steps = [0]
    def ev(e):
        steps[0] += 1
        if steps[0] > MAX_STEPS: raise ValueError("step limit")
        op = e[0]
        if op == "c": return float(e[1])
        if op == "x":
            if e[1] not in row: raise ValueError("missing input " + e[1])
            return float(row[e[1]])
        if op in UNARY: return float(UNARY[op](ev(e[1])))
        try: return float(BINARY[op](ev(e[1]), ev(e[2])))
        except (OverflowError, ValueError, ZeroDivisionError): return 0.0
    return ev(p)

# ---------------- learn: a table in, a law out ----------------
def parse_csv(text):
    lines = [l.strip() for l in text.strip().splitlines() if l.strip() and not l.startswith("#")]
    head = [h.strip() for h in lines[0].split(",")]
    rows = []
    for l in lines[1:]:
        try:
            v = [float(x) for x in l.split(",")]
            if len(v) == len(head) and all(math.isfinite(a) for a in v): rows.append(dict(zip(head, v)))
        except ValueError: pass
    return head, rows

def held_out(i, salt): return int(H(f"{salt}:{i}".encode())[:8], 16) % 5 == 0   # 1 row in 5, fixed by the data's hash

def _solve(A, b):
    """Least squares by normal equations and Gaussian elimination with partial pivoting (pure Python)."""
    k = len(A[0]); M = [[sum(r[i] * r[j] for r in A) for j in range(k)] + [sum(r[i] * y for r, y in zip(A, b))] for i in range(k)]
    for i in range(k): M[i][i] += 1e-12 * (1 + abs(M[i][i]))
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-300: return None
        M[c], M[p] = M[p], M[c]
        for r in range(k):
            if r != c:
                f = M[r][c] / M[c][c]
                for j in range(c, k + 1): M[r][j] -= f * M[c][j]
    return [M[i][k] / M[i][i] for i in range(k)]

def _features(cols):
    F = []
    for a in cols:
        F += [["x", a], ["pow", ["x", a], ["c", 2]], ["pow", ["x", a], ["c", 3]], ["sqrt", ["x", a]], ["log", ["x", a]],
              ["/", ["c", 1], ["x", a]], ["sin", ["x", a]], ["exp", ["x", a]]]
    for i, a in enumerate(cols):
        for b in cols[i + 1:]: F.append(["*", ["x", a], ["x", b]])
        for b in cols:
            if b != a: F.append(["/", ["x", a], ["x", b]])
    return F

def _nrmse(pred, ys):
    m = sum(ys) / len(ys); sd = math.sqrt(sum((y - m) ** 2 for y in ys) / len(ys)) or 1.0
    return math.sqrt(sum((p - y) ** 2 for p, y in zip(pred, ys)) / len(ys)) / sd

def _linear_program(terms, coef):
    e = ["c", coef[0]]
    for t, w in zip(terms, coef[1:]): e = ["+", e, ["*", ["c", w], t]]
    return e

def _fit_sum(F, cols_tr, ys, kmax, evals):
    """Greedy forward selection of up to kmax terms; returns the list of (terms, coef) at each size."""
    vals = [[run(f, r) for r in cols_tr] for f in F]; evals[0] += len(F) * len(cols_tr)
    chosen, out = [], []
    for _ in range(kmax):
        best = None
        for j in range(len(F)):
            if j in chosen or not all(math.isfinite(v) for v in vals[j]): continue
            idx = chosen + [j]; A = [[1.0] + [vals[t][i] for t in idx] for i in range(len(ys))]
            w = _solve(A, ys); evals[0] += len(ys)
            if w is None: continue
            sse = sum((sum(a * c for a, c in zip(row, w)) - y) ** 2 for row, y in zip(A, ys))
            if best is None or sse < best[0] - 1e-15: best = (sse, j, w)
        if best is None: break
        chosen.append(best[1]); out.append(([F[t] for t in chosen], best[2]))
    return out

def _fit_power(cols, tr, target, evals):
    """y = C * prod x^p, fitted in logs; only when every value is positive."""
    if not all(r[target] > 0 and all(r[c] > 0 for c in cols) for r in tr): return None
    A = [[1.0] + [math.log(r[c]) for c in cols] for r in tr]; w = _solve(A, [math.log(r[target]) for r in tr]); evals[0] += len(tr)
    if w is None: return None
    e = ["exp", ["c", w[0]]]
    for c, p in zip(cols, w[1:]):
        if abs(p) > 1e-9: e = ["*", e, ["pow", ["x", c], ["c", round(p, 6)]]]
    return e

def learn(csv_text, target, me, kmax=4, note=""):
    head, rows = parse_csv(csv_text)
    if target not in head or len(rows) < 10: raise ValueError("need the target column and at least 10 rows")
    cols = [c for c in head if c != target]; salt = H(canon(rows))
    tr = [r for i, r in enumerate(rows) if not held_out(i, salt)]; te = [r for i, r in enumerate(rows) if held_out(i, salt)]
    fit = [r for i, r in enumerate(tr) if i % 4]; val = [r for i, r in enumerate(tr) if not i % 4]   # model choice inside training only
    evals = [0]; cands = []
    base = _solve([[1.0] + [r[c] for c in cols] for r in tr], [r[target] for r in tr])
    baseline = _linear_program([["x", c] for c in cols], base) if base else ["c", 0.0]
    for terms, w in _fit_sum(_features(cols), fit, [r[target] for r in fit], kmax, evals): cands.append(_linear_program(terms, w))
    pw = _fit_power(cols, fit, target, evals)
    if pw: cands.append(pw)
    cands.append(baseline)
    def score(p, R): return _nrmse([run(p, r) for r in R], [r[target] for r in R])
    best = min(cands, key=lambda p: (round(score(p, val), 12), len(canon(p))))   # ties go to the shorter program
    # refit the chosen form's constants on all training rows when it is a sum of terms
    if best is not baseline and best[0] != "exp" and best[0] != "*":
        terms = _terms(best)
        w = _solve([[1.0] + [run(t, r) for t in terms] for r in tr], [r[target] for r in tr])
        if w: best = _linear_program(terms, w)
    elif best is not baseline:
        best = _fit_power(cols, tr, target, evals) or best
    body = {"target": target, "inputs": cols, "program": best, "data": salt, "rows": len(rows),
            "held_out": len(te), "split": "sha256(data:i) mod 5 == 0",
            "test_nrmse": round(score(best, te), 9), "baseline_nrmse": round(score(baseline, te), 9),
            "evaluations": evals[0], "parents": [], "note": note}
    return me.make("law", body)

def _terms(p):
    out = []
    while p[0] == "+": out.append(p[2][2]); p = p[1]
    return out[::-1]

def law_reasons(rec):
    b = rec.get("body", {})
    if not isinstance(b, dict) or not isinstance(b.get("program"), list): return ["law has no program"]
    return program_reasons(b["program"])

# ---------------- hold: content-addressed store ----------------
def hold(data, root="held"):
    b = data if isinstance(data, bytes) else canon(data); h = H(b)
    os.makedirs(root, exist_ok=True); p = os.path.join(root, h)
    if not os.path.exists(p):
        with open(p, "wb") as f: f.write(b)
    return h

def get(h, root="held"):
    b = open(os.path.join(root, h), "rb").read()
    if H(b) != h: raise ValueError("held bytes do not match their address")
    return b

# ---------------- compose: a law inside a law ----------------
def compose(outer, inner, column, me, note=""):
    def sub(e):
        if e[0] == "x" and e[1] == column: return inner["body"]["program"]
        return [e[0]] + [sub(a) if isinstance(a, list) else a for a in e[1:]]
    p = sub(outer["body"]["program"])
    why = program_reasons(p)
    if why: raise ValueError(why[0])
    ins = sorted(set(i for i in outer["body"]["inputs"] if i != column) | set(inner["body"]["inputs"]))
    return me.make("law", {"target": outer["body"]["target"], "inputs": ins, "program": p, "parents": [outer["id"], inner["id"]],
                           "via": column, "note": note})

# ---------------- policy: who may write what ----------------
def policy(space, writers, me): return me.make("policy", {"space": space, "writers": {k: sorted(v) for k, v in writers.items()}})

def policy_reasons(rec, pol, owner):
    if signed_reasons(pol) or author(pol) != owner: return ["policy is not signed by the space's owner"]
    if signed_reasons(rec): return ["record does not verify"]
    if rec["kind"] not in pol["body"]["writers"].get(author(rec), []): return ["writer may not write " + rec["kind"] + " here"]
    return []

# ---------------- use and credit ----------------
def use(law, rows, me): return me.make("use", {"law": law["id"], "rows": int(rows)})

def credit(ledger):
    """The search a builder saved others, measured as the law's own evaluations; one credit per (user, law); self-use 0."""
    paid, out = set(), {}
    for rid in sorted(ledger.records):
        r = ledger.records[rid]
        if r["kind"] != "use": continue
        law = ledger.records.get(r["body"]["law"])
        if not law or law["kind"] != "law": continue
        who, by = author(law), author(r)
        if who == by or (by, law["id"]) in paid: continue
        paid.add((by, law["id"])); out[who] = out.get(who, 0) + int(law["body"].get("evaluations", 0))
    return dict(sorted(out.items()))

# ---------------- decisions: proof of what a program did ----------------
def decide(law, inputs, prev, n, me):
    return me.make("decision", {"law": law["id"], "inputs": inputs, "output": run(law, inputs), "prev": prev, "n": n})

def replay(ledger):
    """Re-derive every decision from its law and inputs; returns the failing ids (empty = all equal)."""
    bad = []
    for rid in sorted(ledger.records):
        r = ledger.records[rid]
        if r["kind"] != "decision": continue
        law = ledger.records.get(r["body"]["law"])
        try:
            if law is None or run(law, r["body"]["inputs"]) != r["body"]["output"]: bad.append(rid)
        except ValueError: bad.append(rid)
    return bad

# ---------------- adapt: the kit chooses the cheapest route that meets the goal, and records why ----------------
def _refit(prog, cols, tr, target):
    """Keep a held law's form, fit its constants to this table (sum of terms, or power law)."""
    if prog[0] in ("exp", "*") and _has_exp_head(prog):
        return _fit_power(cols, tr, target, [0])
    terms = _terms(prog) if prog[0] == "+" else []
    if not terms or any(v not in cols for t in terms for v in _vars(t)): return None
    w = _solve([[1.0] + [run(t, r) for t in terms] for r in tr], [r[target] for r in tr])
    return _linear_program(terms, w) if w else None

def _has_exp_head(p):
    while p[0] == "*": p = p[1]
    return p[0] == "exp"

def _vars(p):
    if p[0] == "x": return {p[1]}
    out = set()
    for a in p[1:]:
        if isinstance(a, list): out |= _vars(a)
    return out

def adapt(csv_text, target, me, held, goal=None, note=""):
    """Route 1: a held law as it is. Route 2: a held law's form with constants refitted. Route 3: search (learn).
    Routes are tried in order of cost; the first whose training error meets the bar is kept. The bar: the goal, or 1.5x
    the error the held law had on its own held-out rows (as good as it was where it was found), or 1e-6. Every route tried, its cost and its
    error go into the record, so the choice itself can be replayed and checked."""
    head, rows = parse_csv(csv_text)
    cols = [c for c in head if c != target]; salt = H(canon(rows))
    tr = [r for i, r in enumerate(rows) if not held_out(i, salt)]; te = [r for i, r in enumerate(rows) if held_out(i, salt)]
    def err(p, R): return _nrmse([run(p, r) for r in R], [r[target] for r in R])
    base = _solve([[1.0] + [r[c] for c in cols] for r in tr], [r[target] for r in tr])
    baseline = _linear_program([["x", c] for c in cols], base) if base else ["c", 0.0]
    goal = goal if goal is not None else 0.0
    tried, evals = [], 0
    fits = [h for h in held if h["kind"] == "law" and _vars(h["body"]["program"]) <= set(cols)]
    for route in ("held", "refit"):
        best = None
        for h in sorted(fits, key=lambda h: h["id"]):
            p = h["body"]["program"] if route == "held" else _refit(h["body"]["program"], cols, tr, target)
            if p is None: continue
            evals += len(tr) * (1 if route == "held" else 2); e = err(p, tr)
            if best is None or e < best[0] - 1e-15: best = (e, p, h["id"], float(h["body"].get("test_nrmse", 0.0)))
        if best:
            e_te = err(best[1], te); tried.append({"route": route, "from": best[2], "train_nrmse": round(best[0], 9), "test_nrmse": round(e_te, 9)})
            if best[0] <= max(goal, 1.5 * best[3], 1e-6):   # as good as the law was where it was found, or the goal
                body = {"target": target, "inputs": cols, "program": best[1], "data": salt, "rows": len(rows), "held_out": len(te),
                        "split": "sha256(data:i) mod 5 == 0", "test_nrmse": round(e_te, 9), "baseline_nrmse": round(err(baseline, te), 9),
                        "evaluations": evals, "parents": [best[2]], "route": route, "tried": tried, "note": note}
                return me.make("law", body)
    law = learn(csv_text, target, me, note=note)
    body = dict(law["body"]); body["evaluations"] += evals; body["route"] = "search"; body["tried"] = tried
    return me.make("law", body)

# ---------------- the srcx5 node: a kit law becomes a work record its judge scores ----------------
def to_expr(p, names):
    """The law in the node's expression language (x1..xk, + - * / ^, sqrt log exp sin cos abs)."""
    op = p[0]
    if op == "c": return "(" + repr(float(p[1])) + ")"
    if op == "x": return names[p[1]]
    a = to_expr(p[1], names)
    if op == "neg": return "(-" + a + ")"
    if op == "sqrt": return "sqrt(abs(" + a + "))"
    if op == "log": return "log(abs(" + a + "))"
    if op in ("exp", "sin", "cos", "abs"): return op + "(" + a + ")"
    b = to_expr(p[2], names)
    if op == "pow":
        k = p[2][1] if p[2][0] == "c" else None
        return "(" + a + ")^" + b if k is not None and float(k).is_integer() else "(abs(" + a + "))^" + b
    return "(" + a + op + b + ")"

def work(task, law, me, names=None):
    """A node work record (node4b format): the device signs {task, expr}; the node recomputes error and size itself."""
    if task.get("device") != me.id: raise ValueError("the task was issued to another device")
    names = names or {c: c for c in law["body"]["inputs"]}
    expr = to_expr(law["body"]["program"], names)
    rec = {"task": task, "expr": expr, "dev_pub": me.pub, "dev_sig": me.sign(canon({"task": task, "expr": expr}))}
    rec["hash"] = H(canon(rec)); return rec

class Node:
    """Any srcx5 science node (node4b API): datasets, a task for this device, submit a work record."""
    def __init__(self, url): self.url = url.rstrip("/")
    def _get(self, path): return urllib.request.urlopen(self.url + path, timeout=20).read()
    def datasets(self): return json.loads(self._get("/datasets"))
    def dataset(self, i): return self._get("/dataset/" + i).decode()
    def task(self, dataset, me, field="rsos_lab"): return json.loads(self._get(f"/task?dataset={dataset}&field={field}&device={me.id}"))
    def submit(self, rec):
        body = json.dumps({k: rec[k] for k in ("task", "expr", "dev_pub", "dev_sig")}).encode()
        return json.loads(urllib.request.urlopen(urllib.request.Request(self.url + "/submit", data=body,
                          headers={"Content-Type": "application/json"}), timeout=20).read())

# ---------------- seed: the whole ledger in one held object that regrows it ----------------
def seed(ledger):
    body = zlib.compress("\n".join(json.dumps(ledger.records[r], sort_keys=True, ensure_ascii=False) for r in sorted(ledger.records)).encode(), 9)
    return b"SRCX5-SEED 0.1 " + ledger.root().encode() + b"\n" + body

def grow(b):
    """Regrow a ledger from its seed; every record re-verified; refused unless the root equals the one the seed names."""
    head, body = b.split(b"\n", 1)
    if not head.startswith(b"SRCX5-SEED 0.1 "): raise ValueError("not a seed")
    L = Ledger()
    for line in zlib.decompress(body).decode().split("\n"):
        if line: L.add(json.loads(line))
    if L.dropped or L.root() != head[15:].decode(): raise ValueError("seed does not regrow its root")
    return L

# ---------------- from the node back to the kit: laws the rounds landed, used offline ----------------
def from_expr(expr, names):
    """The node's expression language -> a kit program. names: {"x1": "column", ...}."""
    import ast
    t = ast.parse(expr.replace("^", "**"), mode="eval").body
    BIN = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Pow: "pow"}
    def go(n):
        if isinstance(n, ast.BinOp) and type(n.op) in BIN: return [BIN[type(n.op)], go(n.left), go(n.right)]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub): return ["neg", go(n.operand)]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.UAdd): return go(n.operand)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in UNARY and len(n.args) == 1: return [n.func.id, go(n.args[0])]
        if isinstance(n, ast.Name) and n.id in names: return ["x", names[n.id]]
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool): return ["c", float(n.value)]
        raise ValueError("not in the expression language")
    p = go(t); why = program_reasons(p)
    if why: raise ValueError(why[0])
    return p

def adopt(work_rec, names, target, me, evaluations=0, source=""):
    """A node work record (e.g. one a round landed) held as a kit law. `evaluations` is the search the round declared for it
    (verifiable only by replaying that round, named in `source`); the node's record is named as the parent."""
    return me.make("law", {"target": target, "inputs": sorted(set(names.values())), "program": from_expr(work_rec["expr"], names),
                           "parents": [work_rec["hash"]], "evaluations": int(evaluations), "source": source, "note": "adopted from the node"})

# ---------------- only novelty travels: a table sent as its law plus integer residuals ----------------
def _zz(v): return (v << 1) ^ (v >> 63)
def _varints(ints):
    out = bytearray()
    for v in ints:
        u = _zz(v)
        while True:
            b = u & 0x7F; u >>= 7
            out.append(b | (0x80 if u else 0))
            if not u: break
    return bytes(out)
def _unvarints(b):
    out, u, sh = [], 0, 0
    for x in b:
        u |= (x & 0x7F) << sh; sh += 7
        if not x & 0x80: out.append((u >> 1) ^ -(u & 1)); u, sh = 0, 0
    return out

def delta(law, rows, target, q=1e-9):
    """What the receiver cannot predict: integer residuals of the target in units q, compressed. The receiver holds the law."""
    res = [int(round(r[target] / q)) - int(round(run(law, r) / q)) for r in rows]
    return {"law": law["id"], "q": q, "n": len(rows), "k": b64(zlib.compress(_varints(res), 9))}

def rebuild(law, rows, packet):
    """The target column, exact in units q, from the law, the inputs and the packet."""
    if packet["law"] != law["id"]: raise ValueError("packet is for another law")
    res = _unvarints(zlib.decompress(base64.urlsafe_b64decode(packet["k"])))
    return [int(round(run(law, r) / packet["q"])) + k for r, k in zip(rows, res)]

def known_before(law, rows, target, tol):
    """Share of the target a receiver holding the law knows within tol before any signal arrives (light-time meter)."""
    return sum(abs(run(law, r) - r[target]) <= tol for r in rows) / len(rows)

# ---------------- the genome: any blob (the kit itself, a seed) as chunk records the genome kernel regrows ----------------
def to_genome(data, kind, size=12288):
    """Records in the genome1 format (hash = H(canon(record without hash))): chunks plus one manifest of `kind`."""
    def fin(r): r["hash"] = H(canon(r)); return r
    chunks = [fin({"kind": "chunk", "body": {"part": H(data[i:i + size]), "data": b64(data[i:i + size])}}) for i in range(0, len(data), size)]
    return chunks + [fin({"kind": kind, "body": {"blob": H(data), "parts": [c["body"]["part"] for c in chunks]}})]

def holders(records, n=3):
    """Spread records over n holders so that any n-1 of them hold every record (each record on n-1 holders)."""
    hs = [[] for _ in range(n)]
    for i, r in enumerate(records):
        for j in range(n):
            if j != i % n: hs[j].append(r)
    return hs

# ---------------- erasure coding: any k of n holders regrow a blob, storage n/k (Reed-Solomon over GF(256)) ----------------
_EXP, _LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x; _LOG[_x] = _i; _x <<= 1
    if _x & 0x100: _x ^= 0x11d
for _i in range(255, 512): _EXP[_i] = _EXP[_i - 255]
def _gm(a, b): return 0 if a == 0 or b == 0 else _EXP[_LOG[a] + _LOG[b]]
def _gi(a): return _EXP[255 - _LOG[a]]
def _row(i, k): return [1 if j == i else 0 for j in range(k)] if i < k else [_EXP[((i - k + 1) * j) % 255] for j in range(k)]

def shard(data, k, n):
    """n shards; any k of them regrow `data`. Shards 0..k-1 are the data itself (systematic); the rest are checks."""
    if not 1 <= k <= n <= 255: raise ValueError("need 1 <= k <= n <= 255")
    L = -(-len(data) // k) or 1; d = data + b"\0" * (L * k - len(data)); cols = [d[i * L:(i + 1) * L] for i in range(k)]
    out = []
    for i in range(n):
        if i < k: out.append(cols[i]); continue
        r = _row(i, k); b = bytearray(L)
        for j in range(k):
            c = r[j]
            if c:
                col = cols[j]
                for t in range(L): b[t] ^= _gm(c, col[t])
        out.append(bytes(b))
    return {"k": k, "n": n, "size": len(data), "blob": H(data), "shards": [{"i": i, "data": b64(sh), "hash": H(sh)} for i, sh in enumerate(out)]}

def unshard(meta, have):
    """Regrow from any k shards (list of {"i","data","hash"}); refused unless the result has the blob's hash."""
    k = meta["k"]; good = [s for s in have if H(base64.urlsafe_b64decode(s["data"])) == s["hash"]][:k]
    if len(good) < k: raise ValueError("fewer than k good shards")
    rows = [_row(s["i"], k) for s in good]; datas = [base64.urlsafe_b64decode(s["data"]) for s in good]
    M = [r[:] + [1 if a == b else 0 for b in range(k)] for a, r in enumerate(rows)]   # invert rows over GF(256)
    for c in range(k):
        p = next(r for r in range(c, k) if M[r][c]); M[c], M[p] = M[p], M[c]
        inv = _gi(M[c][c]); M[c] = [_gm(inv, v) for v in M[c]]
        for r in range(k):
            if r != c and M[r][c]:
                f = M[r][c]; M[r] = [a ^ _gm(f, b) for a, b in zip(M[r], M[c])]
    L = len(datas[0]); cols = []
    for i in range(k):
        b = bytearray(L)
        for j in range(k):
            c = M[i][k + j]
            if c:
                for t in range(L): b[t] ^= _gm(c, datas[j][t])
        cols.append(bytes(b))
    data = b"".join(cols)[:meta["size"]]
    if H(data) != meta["blob"]: raise ValueError("regrown bytes do not match the blob")
    return data

# ---------------- one root: a record's inclusion proved by a short path ----------------
def proof(ledger, rid):
    hs = sorted(ledger.records); i = hs.index(rid); path = []
    while len(hs) > 1:
        j = i ^ 1; sib = hs[j] if j < len(hs) else hs[i]
        path.append([sib, i & 1])
        hs = [H((hs[k] + (hs[k + 1] if k + 1 < len(hs) else hs[k])).encode()) for k in range(0, len(hs), 2)]; i //= 2
    return path

def included(root, rid, path):
    h = rid
    for sib, right in path: h = H(((sib + h) if right else (h + sib)).encode())
    return h == root

# ---------------- ledger and checker ----------------
def record_reasons(rec):
    if not isinstance(rec, dict): return ["record unreadable"]
    if len(canon(rec)) > MAX_RECORD: return ["record too large"]
    if rec.get("srcx5") != VERSION or rec.get("kind") not in KINDS: return ["unknown version or kind"]
    why = signed_reasons(rec)
    if why: return why
    if rec["kind"] == "law": return law_reasons(rec)
    return []

class Ledger:
    def __init__(self): self.records, self.dropped = {}, {}
    def add(self, rec):
        why = record_reasons(rec)
        if why: self.dropped[why[0]] = self.dropped.get(why[0], 0) + 1; return "dissipated: " + why[0]
        if rec["id"] in self.records: return "dup"
        self.records[rec["id"]] = rec; return "added"
    def merge(self, recs): return [self.add(r) for r in recs]
    def root(self):
        hs = sorted(self.records) or [H(b"")]
        while len(hs) > 1:
            hs = [H((hs[i] + (hs[i + 1] if i + 1 < len(hs) else hs[i])).encode()) for i in range(0, len(hs), 2)]
        return hs[0]
    def export(self, path):
        with open(path, "w") as f:
            for rid in sorted(self.records): f.write(json.dumps(self.records[rid], sort_keys=True, ensure_ascii=False) + "\n")

def check(path):
    """Every line verified, chains followed, every decision replayed. Returns (ok, message)."""
    L, prev_of = Ledger(), {}
    for i, line in enumerate(open(path, encoding="utf-8"), 1):
        try: rec = json.loads(line)
        except Exception: return False, f"line {i}: not JSON"
        why = record_reasons(rec)
        if why: return False, f"line {i}: {why[0]}"
        L.add(rec)
    for rid, r in L.records.items():
        if r["kind"] == "decision":
            p = r["body"]["prev"]
            if p is not None and (p not in L.records or L.records[p]["kind"] != "decision" or L.records[p]["body"]["n"] != r["body"]["n"] - 1):
                return False, f"decision {rid[:12]}: chain broken"
    bad = replay(L)
    if bad: return False, f"decision {bad[0][:12]}: output does not replay"
    return True, f"ALL PASS: {len(L.records)} records, root {L.root()}"

def selftest():
    """Same bytes on every chip: a fixed workload whose root must be equal on every device and Python (design 1)."""
    import random
    me, L = Me.from_seed("kit1 selftest"), Ledger()
    for name, f, cols in (("fall", lambda t: 4.905 * t * t, ["t"]), ("gravity", lambda a, b, r: 6.674 * a * b / (r * r), ["a", "b", "r"])):
        R = random.Random(name); lines = [",".join(cols + ["y"])]
        for _ in range(200):
            v = [round(R.uniform(0.5, 4.0), 9) for _ in cols]; lines.append(",".join(repr(x) for x in v + [f(*v)]))
        law = learn("\n".join(lines), "y", me); L.add(law); prev = None
        for n in range(50):
            d = decide(law, {c: R.uniform(1, 3) for c in cols}, prev, n, me); L.add(d); prev = d["id"]
    return "selftest root " + L.root()

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["check"] and len(a) == 2:
        ok, msg = check(a[1]); print(msg); sys.exit(0 if ok else 1)
    if a[:1] == ["learn"] and len(a) >= 3:
        me = Me.from_seed(open(a[3]).read().strip()) if len(a) > 3 else Me()
        rec = learn(open(a[1]).read(), a[2], me); print(json.dumps(rec, sort_keys=True, ensure_ascii=False)); sys.exit(0)
    if a[:1] == ["run"] and len(a) == 3:
        print(repr(run(json.load(open(a[1])), json.loads(a[2])))); sys.exit(0)
    if a[:1] == ["selftest"]:
        print(selftest()); sys.exit(0)
    print("usage: srcx5kit.py learn data.csv TARGET [keyseed.txt] | run law.json '{\"x\":1}' | check records.jsonl"); sys.exit(2)
