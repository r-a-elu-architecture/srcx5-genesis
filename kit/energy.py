#!/usr/bin/env python3
"""KIT24: the energy-state protocol (standard library only). RSOS issues nothing: this is the protocol anyone builds on.

Six letter kinds (state, joule, rerun, exchange, accept, condition), each written and hashed on the device that makes it, signed with that device's own key, traced to the seed:
- state:    {"kind":"state", "state": <hash of a held state>, "of": <what it answers, by hash>}
- joule:    a measurement of energy NOT spent because a state was held instead of recomputed:
            {"kind":"joule", "unit": "uJ" | "uAs" (as measured), "baseline": int, "held": int, "saved": baseline - held,
             "method": text, "device": text, "data": <sha256 of the raw readings>, "prev": <this device's previous joule id or "">}
            Integers only (safe integers), in the unit measured; no conversion is invented.
- rerun:    another device repeats a measurement: {"kind":"rerun", "joule": <id>, "baseline": int, "held": int, "saved": int, ...}
- exchange: {"kind":"exchange", "parties": [key ids], "what": <hash>, "before": <state hash>, "after": <state hash>,
             "joules": [joule ids]}; it holds once every party has written an `accept` letter naming it (the writer counts).
- condition: a contract's conditions, which every holder reads the same way from the letters, with no clock and no outside call
            (kind "condition"; the organism's two-party "contract" and "agree" letters from KIT11 stay as they are):
            {"rule": "joule_confirmed", "joule": id, "reruns": n, "tolerance_permille": p}
            {"rule": "exchange_holds", "exchange": id}
            {"rule": "saved_at_least", "unit": u, "amount": int}   (confirmed joules, each counted once)
A daily root of every letter can be stamped (OpenTimestamps on Bitcoin), so anyone sees where the energy goes and what changed.
Good practice taken from the IETF energy-attestation draft (2026): a chain per device (`prev`), Merkle roots, a public anchor."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import seedc as S, quark as Q

def _L(key, seed_id, body, extra=()): return S.letter(key, body, [S.rel("seed", seed_id)] + list(extra))
def state(key, seed_id, state_hash, of): return _L(key, seed_id, {"kind": "state", "state": state_hash, "of": of})
def joule(key, seed_id, unit, baseline, held, method, device, data, prev=""):
    return _L(key, seed_id, {"kind": "joule", "unit": unit, "baseline": baseline, "held": held, "saved": baseline - held,
                             "method": method, "device": device, "data": data, "prev": prev},
              [S.rel("chain", prev)] if prev else [])
def rerun(key, seed_id, j, baseline, held, method, device, data):
    return _L(key, seed_id, {"kind": "rerun", "joule": j["id"], "baseline": baseline, "held": held, "saved": baseline - held,
                             "method": method, "device": device, "data": data}, [S.rel("reruns", j["id"])])
def exchange(key, seed_id, parties, what, before, after, joules):
    return _L(key, seed_id, {"kind": "exchange", "parties": sorted(parties), "what": what, "before": before, "after": after,
                             "joules": sorted(joules)}, [S.rel("rests_on", x) for x in sorted(joules)])
def accept(key, seed_id, ex): return _L(key, seed_id, {"kind": "accept", "exchange": ex["id"]}, [S.rel("accepts", ex["id"])])
def contract(key, seed_id, rule): return _L(key, seed_id, dict(rule, kind="condition"))

def _read(node):
    st = node.read_all(); return {k: L for k, L in node.lib.items() if st[k] == "read"}
def _by_kind(R, k): return {i: L for i, L in R.items() if S.kind(L) == k}
def confirmed(node, reruns=3, tol=100):
    """Joule ids confirmed: at least `reruns` reruns by distinct signers other than the measurer, each saved within tol permille."""
    R = _read(node); js = _by_kind(R, "joule"); rs = _by_kind(R, "rerun"); out = set()
    for jid, J in js.items():
        c = J["content"]
        if not (type(c.get("saved")) is int and c["saved"] == c.get("baseline", 0) - c.get("held", 0) and c["saved"] > 0): continue
        agree = {S.signer(r) for r in rs.values() if node.alias.get(r["content"].get("joule")) == jid and S.signer(r) != S.signer(J)
                 and type(r["content"].get("saved")) is int and abs(r["content"]["saved"] - c["saved"]) * 1000 <= tol * c["saved"]}
        if len(agree) >= reruns: out.add(jid)
    return out
def saved_total(node, unit, reruns=3, tol=100):
    R = _read(node); return sum(R[j]["content"]["saved"] for j in sorted(confirmed(node, reruns, tol)) if R[j]["content"].get("unit") == unit)
def holds(node, ex_id):
    R = _read(node); e = R.get(node.alias.get(ex_id, ex_id))
    if not e or S.kind(e) != "exchange": return False
    signed = {S.signer(e)} | {S.signer(a) for a in _by_kind(R, "accept").values() if node.alias.get(a["content"].get("exchange")) == S.key(e)}
    return set(e["content"].get("parties", [])) <= signed
def evaluate(node, c):
    r = c.get("rule")
    if r == "joule_confirmed": return node.alias.get(c["joule"], c["joule"]) in confirmed(node, c.get("reruns", 3), c.get("tolerance_permille", 100))
    if r == "exchange_holds": return holds(node, c["exchange"])
    if r == "saved_at_least": return saved_total(node, c["unit"]) >= c["amount"]
    return None
def contracts(node):
    """Every read contract's outcome: the same on every holder, from the letters alone."""
    R = _read(node); return {i: evaluate(node, L["content"]) for i, L in sorted(_by_kind(R, "condition").items())}
def daily_root(node):
    """The root over every read letter's id: what gets stamped (OTS) each day."""
    return Q.root_of(sorted(_read(node)))

def contracts_fingerprint(node):
    import hashlib
    lines = sorted(f"{i}|{'-' if v is None else int(bool(v))}" for i, v in contracts(node).items())
    return hashlib.sha256("\n".join(lines).encode()).hexdigest(), len(lines), len(confirmed(node))
