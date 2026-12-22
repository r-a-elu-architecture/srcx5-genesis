#!/usr/bin/env python3
"""KIT23: the system that sees itself (standard library only; reads any kit node).

One reading, from any letter, in every direction at once:
- above:  its parents through the trace, up to the seed (the core of the core), with their depth;
- below:  every letter that names it in its trace, to any depth (children, grandchildren, ...);
- inside: what it holds (an awaiting letter's modules opened and awaiting; a whole's pieces);
- across: its siblings, the letters that share a parent with it (other than the seed alone), or, for letters whose only
          parent is the seed, the others at that first level;
- back:   what came back to it: the letters below it, by kind (openings, co-signatures, growth, recombinations);
- family: above, below, across and every recombination, as one set with one fingerprint.
Only letters the node reads as "read" are seen. The same letters give the same seeing on every holder, in any order received,
and seeing has no depth limit. `whole()` is the system seeing itself: every letter's seeing, as one fingerprint."""
import hashlib, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import seedc as S

def _graph(node):
    st = node.read_all(); keys = sorted(k for k, v in st.items() if v == "read")
    up = {k: sorted({node.alias.get(t, t) for t in S.targets(node.lib[k])} & set(keys)) for k in keys}
    down = {k: [] for k in keys}
    for k in keys:
        for p in up[k]: down[p].append(k)
    return keys, up, {k: sorted(v) for k, v in down.items()}, st

def _walk(start, nxt):
    seen, depth, frontier, d = set(), {}, [start], 0
    while frontier:
        d += 1; new = []
        for x in frontier:
            for y in nxt.get(x, []):
                if y not in seen: seen.add(y); depth[y] = d; new.append(y)
        frontier = sorted(new)
    return depth

def view(node, key, g=None):
    keys, up, down, st = g or _graph(node)
    k = node.alias.get(key, key)
    if k not in up: return None
    gk = node.gkey
    above = _walk(k, up); below = _walk(k, down)
    real = [p for p in up[k] if p != gk]
    if real: sib = sorted({c for p in real for c in down[p]} - {k})
    else: sib = sorted(x for x in keys if x != k and x != gk and [p for p in up[x] if p != gk] == [] and up[x] == up[k])
    L = node.lib[k]; inside = {}
    if S.kind(L) == "awaiting":
        mods = node.modules().get(k, {}); inside = {"count": mods.get("count"), "opened": mods.get("opened"), "awaiting": mods.get("awaiting")}
    elif S.kind(L) == "carry":
        inside = {"pieces": L["content"].get("n"), "regrow_from": L["content"].get("k")}
    back = {}
    for c in below:
        back[S.kind(node.lib[c]) or "letter"] = back.get(S.kind(node.lib[c]) or "letter", 0) + 1
    rec = sorted(x for x in below if any(r["type"] == "recombines" for r in node.lib[x]["trace"]))
    fam = sorted(set(above) | set(below) | set(sib) | {k})
    out = {"letter": k, "kind": S.kind(L), "above": sorted([[d, x] for x, d in above.items()]), "reaches_seed": gk in above or k == gk,
           "below": sorted([[d, x] for x, d in below.items()]), "inside": inside, "across": sib, "back": dict(sorted(back.items())),
           "recombinations": rec, "family_size": len(fam), "family_fingerprint": hashlib.sha256("".join(fam).encode()).hexdigest()}
    return out

def whole(node):
    """The system seeing itself: every read letter's view, in one fingerprint (and the views)."""
    g = _graph(node); views = {k: view(node, k, g) for k in g[0]}
    return hashlib.sha256(S.canon(views)).hexdigest(), views

# ---------------- KIT24: one fingerprint that every kernel (Python, JavaScript, C) computes the same ----------------
def counts_fingerprint(node):
    """sha256 over sorted lines 'id|above|below|across|deepest' for every read letter; the same reading in every kernel."""
    g = _graph(node); lines = []
    for k in g[0]:
        v = view(node, k, g)
        lines.append(f"{k}|{len(v['above'])}|{len(v['below'])}|{len(v['across'])}|{max([d for d, _ in v['above']] or [0])}")
    return hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest(), len(lines)
