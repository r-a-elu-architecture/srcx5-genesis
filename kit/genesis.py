#!/usr/bin/env python3
"""KIT24 (copied from kit22/genesis.py and changed: members are added or removed later by `member` letters signed by the seed's
identity, applied in the order of their `seq`; the continuation counts the members in force). KIT22 (copied from kit21/genesis.py and changed: the continuation set carries each member's kind, and a `continue` counts only when
at least `threshold` distinct members, with at least one of each required kind among them, name the same next key; the
core carries no statement in clear: provenance and the rest await).
The seed's core carries, under the one signature of the seed's own key:
- `cosigner`: the key id of the active srcx5 worker agent; the seed reads as complete once that agent's `cosign` letter
  over the seed is held (until then: awaiting its co-signer). Needed once; nothing afterwards waits on it.
- `provenance`: the statement of how the seed was made (by its owner together with Claude) and the root of the whole
  lineage as an awaiting letter (kit14), so every part of the making can open step by step and be checked.
- `continuation`: a set of keys (people, devices, agents) and a threshold: when that many distinct keys of the set each
  write a `continue` letter naming the same next key, that key joins the seed's line (its rules are then in force).
- `awaiting_rules`: the place of C (the organism grows its own rules by acknowledged standing) as an awaiting letter
  written at genesis by the seed's key; it opens only by an opening from the seed's line (the seed's key or a continued key).
Everything else (letters, laws, savings, modules, openings) stays as before: anyone writes, no one's key is needed."""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import seedc as S, awaiting as A

def core(cosigner_key_id, members, threshold, kinds_required, c_awaiting_root):
    """members: [(kind, key_id)]."""
    return {"cosigner": cosigner_key_id,
            "continuation": {"members": [{"kind": k, "id": i} for k, i in sorted(members, key=lambda m: (m[1], m[0]))],
                             "keys": sorted(i for _, i in members), "threshold": threshold, "kinds_required": sorted(kinds_required)},
            "awaiting_rules": {"C": {"root": c_awaiting_root, "count": 1}}}

class Node(A.Node):
    def members_now(self):
        """{key id: kind}: the genesis members, then every `member` letter signed by the seed's identity, by seq."""
        g = self.seed()
        if not g: return {}
        c = g["content"].get("core", {}).get("continuation", {}); out = {m.get("id"): m.get("kind") for m in c.get("members", []) if isinstance(m, dict)}
        ident = g["content"].get("identity", {}); iid = S.key_id(ident.get("alg"), ident.get("pub")) if ident.get("pub") else None
        ms = sorted((L["content"].get("seq"), k) for k, L in self.lib.items() if S.kind(L) == "member" and S.signer(L) == iid and L["signature"].get("alg") == "ed25519" and S.sig_ok(L, S.ed_verify)
                    and type(L["content"].get("seq")) is int)
        for _, k in ms:
            m = self.lib[k]["content"]
            if m.get("action") == "add" and m.get("member_kind") in ("person", "device", "agent") and isinstance(m.get("id"), str): out[m["id"]] = m["member_kind"]
            elif m.get("action") == "remove": out.pop(m.get("id"), None)
        return out
    def _core(self):
        g = self.seed(); return g["content"].get("core", {}) if g else {}
    def _identity(self, g):
        ids = super()._identity(g); c = g["content"].get("core", {}).get("continuation")
        if not c: return ids
        kind_of = self.members_now(); members, need = set(kind_of), c.get("threshold", 0)
        required = set(c.get("kinds_required", []))
        if not (type(need) is int and need >= 1): return ids
        votes = {}
        for k in sorted(self.lib):
            L = self.lib[k]
            if S.kind(L) != "continue" or S.signer(L) not in members or not self._ok_sig(L): continue
            if self.gkey not in {self.alias.get(t) for t in S.targets(L, "seed")}: continue
            votes.setdefault(L["content"].get("next"), set()).add(S.signer(L))
        for nxt in sorted(n for n, v in votes.items() if isinstance(n, str) and len(v) >= need and required <= {kind_of.get(x) for x in v}):
            if nxt not in ids: ids.append(nxt)
        return ids
    def _kind(self, L):
        k, c = S.kind(L), L["content"]
        if k == "cosign":
            if S.signer(L) != self._core().get("cosigner"): return "signature (not the named co-signer)"
            if self.alias.get(c.get("seed")) != self.gkey: return "content.seed"
            return None
        if k == "continue":
            if S.signer(L) not in self.members_now(): return "signature (not in the continuation set)"
            if not isinstance(c.get("next"), str): return "content.next"
            return None
        if k == "open":
            a = self.find(c.get("awaiting"))
            if a and S.kind(a) == "awaiting" and a["content"].get("root") == self._core().get("awaiting_rules", {}).get("C", {}).get("root"):
                if S.signer(L) not in self._ids: return "signature (C opens from the seed's line)"
        return super()._kind(L)
    def complete(self):
        """The first block is complete once the named co-signer's letter over the seed is read."""
        st = self.read_all()
        return any(S.kind(L) == "cosign" and st[k] == "read" for k, L in self.lib.items())
    def c_open(self):
        r = self._core().get("awaiting_rules", {}).get("C", {}).get("root")
        return any(S.kind(m) == "open" and self.status(S.key(m)) == "read" and self.find(m["content"]["awaiting"])["content"]["root"] == r
                   for m in self.lib.values()) if self.read_all() is not None else False
