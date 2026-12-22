#!/usr/bin/env python3
"""KIT12: the quark. One small part that carries the whole:
- the seed (the generator: guide, genome, laws, identity), the same for every holder;
- the root of the whole organism and the chain of roots per period (the fingerprint and address of past and present);
- the readers themselves as text (the Python reader and the C device kernel), each with its own fingerprint.
From one quark: the readers are rebuilt, the seed is read, every letter of the whole is located by its address and
pulled from whoever holds it, and each is verified exactly (its own hash; the index against the root; or a single
letter by a path of log2(n) hashes). What no reachable holder holds is named exactly by address as waiting.
Waste: work done again where its result is already held, and draw beyond work, found at every
level (device, holder, network, between organisms); each becomes a signal and a saving proposal, counted once acknowledged.
The quark holds no count and no list: its size does not grow with the organism."""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import seedc as S, organism as O
D = O.D; q = O.q
FORM = "rsos-quark/1"; CARRIED = ("read_seed_from_text.py", "seedk.c")

def _h(a, b): return hashlib.sha256((a + b).encode()).hexdigest()
def levels(keys):
    """The same tree as Node.root: sorted keys, pairs joined as text, the last duplicated when odd."""
    lv = [sorted(keys) or [hashlib.sha256(b"").hexdigest()]]
    while len(lv[-1]) > 1:
        x = lv[-1]; lv.append([_h(x[i], x[i + 1] if i + 1 < len(x) else x[i]) for i in range(0, len(x), 2)])
    return lv
def root_of(keys): return levels(keys)[-1][0]
def path(lv, k):
    i = lv[0].index(k); out = []
    for x in lv[:-1]:
        j = i ^ 1; out.append([x[j] if j < len(x) else x[i], "R" if i % 2 == 0 else "L"]); i //= 2
    return out
def on_path(k, prf, root):
    h = k
    for sib, side in prf: h = _h(h, sib) if side == "R" else _h(sib, h)
    return h == root

def make_quark(seed_letter, root, chain):
    carried = {n: open(os.path.join(HERE, n), encoding="utf-8").read() for n in CARRIED}
    return {"quark": FORM, "seed": seed_letter, "root": root, "chain": list(chain), "carried": carried,
            "fingerprints": {n: "sha256:" + hashlib.sha256(t.encode("utf-8")).hexdigest() for n, t in carried.items()}}
def size(quark): return len(S.canon(quark))

# ---------------- holders, and waking from one quark ----------------
class Holder:
    """Any holder: some letters, the index of the whole (the sorted addresses), optionally the quark. A holder may lie."""
    def __init__(self, name, letters, index, quark=None, lies=False):
        self.name, self.lib, self.index, self.quark, self.lies = name, {S.key(L): L for L in letters}, list(index), quark, lies
    def give_index(self): return list(reversed(self.index)) + ["sha256:" + "f" * 64] if self.lies else list(self.index)
    def give(self, k):
        L = self.lib.get(k)
        if L is None: return None
        if self.lies: L = json.loads(json.dumps(L)); L["content"]["_changed"] = 1
        return L

def wake(quark, holders):
    """From one quark and whatever holders answer: the verified index, every letter pulled by address, the rest waiting."""
    rep = {"index_rejected": 0, "letters_rejected": 0, "pulled": 0, "waiting": []}
    index = None
    for h in holders:
        ix = h.give_index()
        if root_of(ix) == quark["root"]: index = sorted(ix); break
        rep["index_rejected"] += 1
    if index is None: return None, rep
    got = {S.key(quark["seed"]): quark["seed"]}
    for k in index:
        if k in got: continue
        for h in holders:
            L = h.give(k)
            if L is None: continue
            if S.key(L) == k: got[k] = L; rep["pulled"] += 1; break
            rep["letters_rejected"] += 1
        else: rep["waiting"].append(k)
    n = O.Node(); n.take_all(list(got.values())); return n, rep

# ---------------- waste, at every level ----------------
def work_body(law, host, at, device_note=""):
    """A record of work done: what it took in (the data's hash), what it gave (the program's hash), what it cost."""
    b = law["body"]
    return {"kind": "work", "input": b["data"], "output": hashlib.sha256(S.canon(b["program"])).hexdigest(),
            "evaluations": b["evaluations"], "host": host["id"], "at": at, **({"note": device_note} if device_note else {})}
def draw_body(joules_drawn, joules_worked, period):
    return {"kind": "draw", "joules_drawn": joules_drawn, "joules_worked": joules_worked, "period": period}

def waste_map(nodes):
    """nodes: the organisms (each a Node). Returns every place where work was done again with its result already held
    (in the same organism or another), and every draw beyond work, with the level where it sits and its joules."""
    works, out = [], []
    for oi, n in enumerate(nodes):
        st = n.read_all()
        for k in sorted(n.lib):
            L = n.lib[k]
            if st[k] != "read": continue
            if S.kind(L) == "work":
                host = n.find(L["content"]["host"])
                works.append((oi, k, L, O.owner_of(n, S.signer(L)), D(L["content"]["evaluations"]) * D(host["content"]["joules_per_unit"])))
            if S.kind(L) == "draw":
                c = L["content"]; extra = D(c["joules_drawn"]) - D(c["joules_worked"])
                if extra > 0: out.append({"level": "device", "what": "draw beyond work", "letter": k, "by": S.signer(L), "joules": q(extra)})
    first = {}
    for oi, k, L, own, j in sorted(works, key=lambda w: (w[0], w[2]["content"]["at"], w[1])):   # earlier organism, then earlier work
        key_ = (L["content"]["input"], L["content"]["output"])
        if key_ not in first: first[key_] = (oi, k, L, own); continue
        fo, fk, fL, fown = first[key_]
        lvl = ("organisms" if fo != oi else "device" if S.signer(fL) == S.signer(L) else "holder" if fown == own else "network")
        out.append({"level": lvl, "what": "work done again, its result already held", "letter": k, "held_in": fk, "by": S.signer(L),
                    "held_by": S.signer(fL), "joules": q(j)})
    return sorted(out, key=lambda w: (w["level"], w["letter"]))
