#!/usr/bin/env python3
"""KIT10: the whole cycle, assembled on the KIT8c seed (seedc.py, unchanged).
A need with its offer -> RSOS AI agents build children from parents and land them -> the saving as a snapshot of physical
meters -> rates read from the state of each instant, for any asset -> an invoice split along the lineage to the people
behind the agents -> payment on any rail, received in any asset -> receipt by the payer, confirmation by the payee -> the
settlement holds the closed cycle. Value moves with everything, in both directions; nothing is stated beyond what each
letter measures."""
import hashlib, json, os, sys
from decimal import Decimal, ROUND_DOWN, getcontext
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import srcx5kit as K, seedc as S
getcontext().prec = 60
Q = Decimal("0.000000000000000001")   # 18 places: small units of any asset stay exact
def D(x): return Decimal(str(x))
def q(x): return format(D(x).quantize(Q, rounding=ROUND_DOWN), "f")   # plain decimal, never exponent form

# ---------------- the saving as a snapshot of physical meters ----------------
def snapshot(evaluations, host):
    c = host["content"]
    return {"evaluations": evaluations, "joules": q(D(evaluations) * D(c["joules_per_evaluation"])), "seconds": q(D(evaluations) * D(c["seconds_per_evaluation"]))}
def meter_v3(need, law, host, rule_id, cost=None):
    _, rows = K.parse_csv(need["content"]["table"])
    scratch = cost["content"]["evaluations"] if cost else S.scratch(need)
    saved = scratch - len(rows); uses = need["content"].get("uses", 1)          # the need recurs: each use is saved again
    b = {"kind": "meter", "rule": rule_id, "need": need["id"], "law": law["id"], "host": host["id"], "error": S.fit(need, law),
         "scratch": scratch, "used": len(rows), "saved": saved, "uses": uses, "snapshot": snapshot(saved * uses, host)}
    if cost: b["cost"] = cost["id"]
    return b

# ---------------- lineage: builders along the line, people behind the agents ----------------
def lineage(node, law):
    out, cur = [], law
    while cur is not None:
        out.append(cur)
        parents = [node.find(t) for t in S.targets(cur, "inheritance")]
        parents = [p for p in parents if p is not None and S.kind(p) == "law"]
        cur = parents[0] if parents else None
    return out
def person_of(node, agent_key_id):
    bs = sorted(k for k, L in node.lib.items() if S.kind(L) == "agent" and L["content"].get("agent") == agent_key_id)
    return S.signer(node.lib[bs[0]]) if bs else agent_key_id
def people_on_line(node, law):
    seen = []
    for L in lineage(node, law):
        p = person_of(node, S.signer(L))
        if p not in seen: seen.append(p)
    return seen

# ---------------- the invoice: one rule, recomputable by anyone ----------------
def invoice_body(node, need, meter, rate_pay, receive):
    """amount (payer's asset) = joules saved x rate(payer asset per joule at the instant) x the offer's share.
    Each person on the line gets an equal part (the split of a unanimity game along the lineage), paid in the asset that
    person chose, converted through the same physical unit at the same instant: amount x rate(B) / rate(A)."""
    off = need["content"]["offer"]
    amount = D(meter["content"]["snapshot"]["joules"]) * D(rate_pay["content"]["value"]) * D(off["share"])
    amount = D(q(amount))
    people = people_on_line(node, node.find(meter["content"]["law"]))
    part = D(q(amount / len(people))); rest = amount - part * len(people)
    payouts = []
    for i, p in enumerate(people):
        a = part + (rest if i == 0 else 0)
        r_letter = receive[p]
        rb = node.find(r_letter["content"]["rate"])
        payouts.append({"person": p, "share": q(a), "asset": rb["content"]["asset"], "amount": q(a * D(rb["content"]["value"]) / D(rate_pay["content"]["value"])),
                        "rate": rb["id"], "receive": r_letter["id"]})
    return {"kind": "invoice", "need": need["id"], "meter": meter["id"], "asset": rate_pay["content"]["asset"], "rate": rate_pay["id"],
            "amount": q(amount), "payouts": payouts}

class Node(S.Node):
    def _kind(self, L):
        k, c = S.kind(L), L["content"]
        if not (k == "meter" and "snapshot" in c):
            why = super()._kind(L)
            if why: return why
        if k == "meter" and "snapshot" in c:
            rule, need, law, host = (self.find(c.get(x)) for x in ("rule", "need", "law", "host"))
            if not rule or rule["content"].get("meter") != "v3" or self.status(S.key(rule)) != "read": return "content.rule"
            if not all(x is not None and self.status(S.key(x)) == "read" for x in (need, law, host)): return "content"
            cost = self.find(c["cost"]) if "cost" in c else None
            if "cost" in c and (cost is None or self.status(S.key(cost)) != "read" or cost["content"].get("need") != need["id"]): return "content.cost"
            want = meter_v3(need, law, host, c["rule"], cost)
            for f in ("error", "scratch", "used", "saved", "uses", "snapshot"):
                if c.get(f) != want[f]: return "content." + f
            if want["error"] is None or float(want["error"]) > float(need["content"]["tolerance"]): return "content.error"
        if k == "invoice":
            need, meter, rp = self.find(c.get("need")), self.find(c.get("meter")), self.find(c.get("rate"))
            if not all(x is not None and self.status(S.key(x)) == "read" for x in (need, meter, rp)): return "content"
            if rp["content"].get("asset") != need["content"]["offer"]["asset"]: return "content.rate"
            receive = {}
            for p in c.get("payouts", []):
                r = self.find(p.get("receive"))
                if not r or self.status(S.key(r)) != "read" or S.signer(r) != p.get("person"): return "content.payouts"
                receive[p["person"]] = r
            try: want = invoice_body(self, need, meter, rp, receive)
            except Exception: return "content.payouts"
            for f in ("amount", "payouts", "asset"):
                if c.get(f) != want[f]: return "content." + f
            on_line = {S.signer(x) for x in lineage(self, self.find(meter["content"]["law"]))} | {p["person"] for p in c["payouts"]}
            if S.signer(L) not in on_line: return "signature (not on the line)"
        if k == "receive":
            rt = self.find(c.get("rate"))
            if not rt or S.kind(rt) != "rate": return "content.rate"
        if k == "receipt":
            inv = self.find(c.get("invoice"))
            if not inv or self.status(S.key(inv)) != "read": return "content.invoice"
            need = self.find(inv["content"]["need"])
            if S.signer(L) != S.signer(need): return "signature (not the payer)"
            pay = [p for p in inv["content"]["payouts"] if p["person"] == c.get("person")]
            if not pay or c.get("asset") != pay[0]["asset"] or c.get("amount") != pay[0]["amount"]: return "content.amount"
            if not (isinstance(c.get("reference"), str) and len(c["reference"]) == 64 and all(ch in "0123456789abcdef" for ch in c["reference"])): return "content.reference"
        if k == "received":
            rc = self.find(c.get("receipt"))
            if not rc or self.status(S.key(rc)) != "read": return "content.receipt"
            if S.signer(L) != rc["content"]["person"]: return "signature (not the payee)"
        return None

    def cycles(self):
        """Closed cycles: an invoice whose every payout has the payer's receipt and the payee's confirmation (the first of each counts)."""
        st = self.read_all(); out = []
        for k in sorted(self.lib):
            inv = self.lib[k]
            if S.kind(inv) != "invoice" or st[k] != "read": continue
            done = []
            for p in inv["content"]["payouts"]:
                rcs = sorted(x for x, L in self.lib.items() if S.kind(L) == "receipt" and st[x] == "read" and self.alias.get(L["content"]["invoice"]) == k and L["content"]["person"] == p["person"])
                confirmed = [r for r in rcs if any(S.kind(L) == "received" and st[x] == "read" and self.alias.get(L["content"]["receipt"]) == r for x, L in self.lib.items())]
                if not confirmed: break                           # closed by the first receipt the person confirmed; others change nothing
                done.append({"person": p["person"], "asset": p["asset"], "amount": p["amount"], "receipt": confirmed[0]})
            if len(done) == len(inv["content"]["payouts"]):
                out.append({"invoice": k, "asset": inv["content"]["asset"], "amount": inv["content"]["amount"], "paid": done})
        return out

def settle(node, s, gid, prev):
    cyc = node.cycles()
    acc = [[a, v] for a, v in sorted(node.balances()["balances"].items())]
    h = 0 if prev is None else prev["content"]["height"] + 1
    tr = [S.rel("seed", gid)] + ([S.rel("evolutionary", prev["id"])] if prev else [])
    return S.letter(s, {"kind": "settle", "height": h, "accounts": acc, "accounts_root": S.mroot(acc), "root": node.root(),
                        "cycles": [[c["invoice"], c["asset"], c["amount"], len(c["paid"])] for c in cyc], "cycles_root": S.mroot([[c["invoice"], c["amount"]] for c in cyc])}, tr)
