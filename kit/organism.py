#!/usr/bin/env python3
"""KIT11: the organism, assembled on the seed (seedc.py and cycle.py unchanged).
Every holder (sensor, router, robot, phone with its agent, person, company, city, data centre) saves for some and needs
from others. A saving is a letter from the one who saved, counted only when the one who needed it acknowledges it
(Law 0: no claim on anyone without their own letter). The savings form one graph; the graph clears itself; only each
holder's net position leaves, through any rail, at the rate of the instant. A builder's saving is recorded net: the
energy its own building spent is subtracted (idle capacity is not zero energy). Also here: delay-tolerant settlement,
the personal store with consent per letter, a contract written as a law that signals and heals, and the whole organism
regrown from any 3 of 10 fragments."""
import base64, hashlib, json, os, sys
from decimal import Decimal, ROUND_DOWN
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import srcx5kit as K, seedc as S, cycle as C
D = C.D; q = C.q

# ---------------- holders and their savings ----------------
def owner_of(node, key_id):
    """The owner a device or agent is bound to (the first holder letter naming it); itself if unbound."""
    hs = sorted(k for k, L in node.lib.items() if S.kind(L) == "holder" and L["content"].get("holder") == key_id)
    return S.signer(node.lib[hs[0]]) if hs else key_id
def holder(owner, device_signer, kind_name, host_id):
    """A device or agent bound to its owner (person, company, city); written by the owner."""
    return {"kind": "holder", "holder": S.key_id(device_signer.alg, device_signer.pub), "is": kind_name, "host": host_id}

def saving_body(work, units, host, spent_units=0, need=None):
    """work: what was not done by the one who needed (e.g. 'bytes not fetched', 'evaluations not run');
    units: how many; spent_units: what the saver itself spent to make it possible. Net joules = (units - spent) x J/unit."""
    j = D(host["content"]["joules_per_unit"]); s = D(host["content"]["seconds_per_unit"])
    return {"kind": "saving", "work": work, "units": units, "spent_units": spent_units, "host": host["id"],
            "snapshot": {"joules_saved": q(D(units) * j), "joules_spent": q(D(spent_units) * j), "joules_net": q(D(units - spent_units) * j),
                         "seconds_net": q(D(units - spent_units) * s)}, **({"need": need} if need else {})}

class Node(C.Node):
    def _kind(self, L):
        k, c = S.kind(L), L["content"]
        if k == "saving":
            host = self.find(c.get("host"))
            if not host or S.kind(host) != "host" or self.status(S.key(host)) != "read": return "content.host"
            if not (type(c.get("units")) is int and type(c.get("spent_units")) is int and 0 <= c["spent_units"]): return "content.units"
            if c.get("snapshot") != saving_body(c["work"], c["units"], host, c["spent_units"])["snapshot"]: return "content.snapshot"
            if D(c["snapshot"]["joules_net"]) < 0: return "content.snapshot (no saving)"
            return None
        if k == "ack":
            sv = self.find(c.get("saving"))
            if not sv or S.kind(sv) != "saving" or self.status(S.key(sv)) != "read": return "content.saving"
            return None
        if k == "contract":
            if len(c.get("parties", [])) != 2: return "content.parties"
            return None
        if k == "agree":
            ct = self.find(c.get("contract"))
            if not ct or S.kind(ct) != "contract" or S.signer(L) not in ct["content"]["parties"]: return "signature (not a party)"
            return None
        return super()._kind(L)

    # ---- the graph of acknowledged savings: edge needer -> saver, value = net joules ----
    def edges(self):
        st = self.read_all(); out = []
        for k in sorted(self.lib):
            L = self.lib[k]
            if S.kind(L) != "ack" or st[k] != "read": continue
            sv = self.find(L["content"]["saving"]); saver, needer = owner_of(self, S.signer(sv)), owner_of(self, S.signer(L))
            if saver == needer: continue
            first = sorted(x for x, A in self.lib.items() if S.kind(A) == "ack" and st[x] == "read" and self.alias.get(A["content"]["saving"]) == S.key(sv))[0]
            if first != k: continue                       # one acknowledgement counts once
            out.append((needer, saver, D(sv["content"]["snapshot"]["joules_net"]), S.key(sv)))
        return out

def gross(edges): return sum((e[2] for e in edges), D(0))
def net_positions(edges):
    pos = {}
    for a, b, v, _ in edges: pos[a] = pos.get(a, D(0)) - v; pos[b] = pos.get(b, D(0)) + v
    return {k: v for k, v in sorted(pos.items())}
def cycle_only(edges):
    """The field's cycle-restricted netting: cancel directed cycles (by the smallest value on each), leave open chains as they are."""
    g = {}
    for a, b, v, _ in edges: g[(a, b)] = g.get((a, b), D(0)) + v
    while True:
        adj = {}
        for (a, b), v in sorted(g.items()):
            if v > 0: adj.setdefault(a, []).append(b)
        cyc = None
        def dfs(u, path, onpath):
            nonlocal cyc
            for w in adj.get(u, []):
                if cyc: return
                if w in onpath: cyc = path[path.index(w):] + [w]; return
                dfs(w, path + [w], onpath | {w})
        for s in sorted(adj):
            dfs(s, [s], {s})
            if cyc: break
        if not cyc: return sum((v for v in g.values() if v > 0), D(0))
        m = min(g[(cyc[i], cyc[i + 1])] for i in range(len(cyc) - 1))
        for i in range(len(cyc) - 1): g[(cyc[i], cyc[i + 1])] -= m
def residual(edges):
    """What must leave the organism after the whole graph clears: every holder's net, nothing else (path-enabled bound)."""
    return sum((v for v in net_positions(edges).values() if v > 0), D(0))
def residual_plan(edges, rate_eur_per_joule):
    """Net debtors to net creditors, in order (largest first, then key), joules and EUR at the instant's rate."""
    pos = net_positions(edges)
    debt = sorted(((-v, k) for k, v in pos.items() if v < 0), key=lambda x: (-x[0], x[1]))
    cred = sorted(((v, k) for k, v in pos.items() if v > 0), key=lambda x: (-x[0], x[1]))
    plan, i, j = [], 0, 0
    debt = [[v, k] for v, k in debt]; cred = [[v, k] for v, k in cred]
    while i < len(debt) and j < len(cred):
        m = min(debt[i][0], cred[j][0])
        plan.append({"from": debt[i][1], "to": cred[j][1], "joules": q(m), "EUR": q(m * D(rate_eur_per_joule))})
        debt[i][0] -= m; cred[j][0] -= m
        if debt[i][0] == 0: i += 1
        if cred[j][0] == 0: j += 1
    return plan

# ---------------- a contract written as a law: invariant, scope, check, response (signal and heal) ----------------
def contract_check(node, contract):
    """Invariant: in each period the provider's acknowledged net joules to the receiver reach the floor.
    Response: a period below the floor signals, and heals by reducing the receiver's share for that period in proportion."""
    c = contract["content"]; prov, recv = c["provider"], c["receiver"]; floor = D(c["floor_joules"])
    per = {}
    for a, b, v, k in node.edges():
        if a == recv and b == prov:
            p = node.find(k)["content"].get("period")
            if p is not None: per[p] = per.get(p, D(0)) + v
    out = []
    for p in c["periods"]:
        got = per.get(p, D(0))
        if got >= floor: out.append({"period": p, "held": True})
        else: out.append({"period": p, "held": False, "signal": f"below floor by {q(floor - got)} J", "heal_share": q(D(c["share"]) * got / floor)})
    return out

# ---------------- the personal store: nothing leaves without consent ----------------
def export_with_consent(letters, person_key_id):
    consents = {L["content"]["letter"] for L in letters if S.kind(L) == "consent" and S.signer(L) == person_key_id}
    mine = [L for L in letters if S.signer(L) == person_key_id and S.kind(L) == "personal"]
    return [L for L in mine if L["id"] in consents] + [L for L in letters if S.kind(L) == "consent" and S.signer(L) == person_key_id and L["content"]["letter"] in {x["id"] for x in mine}]

# ---------------- delay-tolerant exchange: two bodies, a link that comes and goes ----------------
def delay_exchange(lettersA, lettersB, schedule, delay):
    """Earth holds A, Mars holds B. At each tick listed in `schedule` the link is up; a letter sent at tick t arrives at
    t + delay. No round trip is ever made: each side sends what it holds and the other takes it. Returns both nodes."""
    nA, nB = Node(), Node(); nA.take_all(lettersA); nB.take_all(lettersB)
    inflight = []
    for t in range(max(schedule) + delay + 1):
        for (when, to, L) in [x for x in inflight if x[0] == t]: (nA if to == "A" else nB).take(L)
        inflight = [x for x in inflight if x[0] != t]
        if t in schedule:
            for L in list(nA.lib.values()): inflight.append((t + delay, "B", L))
            for L in list(nB.lib.values()): inflight.append((t + delay, "A", L))
    return nA, nB

# ---------------- the whole regrown from any 3 of 10 fragments ----------------
def fragments(letters, k=3, n=10):
    return K.shard(S.to_lines(letters).encode("utf-8"), k, n)        # {"k","n","size","blob","shards":[...]}
def regrow(meta, some):
    return S.from_lines(K.unshard(meta, some).decode("utf-8"))
