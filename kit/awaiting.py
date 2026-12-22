#!/usr/bin/env python3
"""KIT14: everything awaiting, opening step by step (kit13's files unchanged; this file adds).
- Any author (a person, an agent, a robot, a company) writes one `awaiting` letter: the root over its modules, each module
  held as sha256(salt + module). The letter is the same small size however many modules or however large they are.
  Every holder sees how many modules await and where they sit; their content lands only when opened.
- Opening is one `open` letter: the module, its salt and its path to the root. Every holder receives it and it is active
  everywhere at once; the seed and the awaiting letter are unchanged.
- A letter that does not match its place is signalled and left aside (unread at content.path), never landed there.
- Opening for some: an open letter carried only to some holders is active there and awaiting elsewhere.
- Growth while awaiting: a new awaiting letter with an evolutionary relation to the earlier one; every earlier opening stays.
- No author is needed by any other: each author's modules await and open by their own letters, on the same seed."""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import seedc as S, organism as O, quark as Q

def leaf(module, salt): return hashlib.sha256(bytes.fromhex(salt) + S.canon(module)).hexdigest()
def commit(modules_with_salts):
    """[(module, salt_hex)] -> (root, levels, leaves in module order)."""
    lv_ = [leaf(m, s) for m, s in modules_with_salts]; lv = Q.levels(lv_); return lv[-1][0], lv, lv_
def awaiting_body(root, count, note=""):
    return {"kind": "awaiting", "root": root, "count": count, **({"note": note} if note else {})}
def open_body(awaiting_id, module, salt, levels):
    return {"kind": "open", "awaiting": awaiting_id, "module": module, "salt": salt, "path": Q.path(levels, leaf(module, salt))}
def open_letter(signer, seed_id, awaiting_id, module, salt, levels, body=None):
    """An opening always names its awaiting letter in its trace, so it waits for it by need."""
    return S.letter(signer, body or open_body(awaiting_id, module, salt, levels), [S.rel("seed", seed_id), S.rel("opens", awaiting_id)])

class Node(O.Node):
    def _kind(self, L):
        k, c = S.kind(L), L["content"]
        if k == "awaiting":
            r = c.get("root")
            if not (isinstance(r, str) and len(r) == 64 and all(ch in "0123456789abcdef" for ch in r)): return "content.root"
            if not (type(c.get("count")) is int and c["count"] >= 1): return "content.count"
            return None
        if k == "open":
            a = self.find(c.get("awaiting"))
            if not a or S.kind(a) != "awaiting" or self.status(S.key(a)) != "read": return "content.awaiting"
            salt = c.get("salt")
            if not (isinstance(salt, str) and len(salt) == 64): return "content.salt"
            try: lf = leaf(c["module"], salt)
            except Exception: return "content.module"
            if not isinstance(c.get("path"), list) or not Q.on_path(lf, c["path"], a["content"]["root"]): return "content.path"
            return None
        return super()._kind(L)

    def modules(self):
        """Per awaiting letter: count, opened (module names), awaiting (count). Read as a pure function of what is held."""
        st = self.read_all(); out = {}
        for k in sorted(self.lib):
            L = self.lib[k]
            if S.kind(L) == "awaiting" and st[k] == "read": out[k] = {"author": S.signer(L), "count": L["content"]["count"], "opened": set()}
        for k in sorted(self.lib):
            L = self.lib[k]
            if S.kind(L) == "open" and st[k] == "read":
                a = self.alias.get(L["content"]["awaiting"]); out[a]["opened"].add(leaf(L["content"]["module"], L["content"]["salt"]))
        return {a: {"author": v["author"], "count": v["count"], "opened": len(v["opened"]), "awaiting": v["count"] - len(v["opened"])} for a, v in out.items()}
    def active(self):
        """Every opened module's content, by its leaf."""
        st = self.read_all()
        return {leaf(L["content"]["module"], L["content"]["salt"]): L["content"]["module"] for k, L in sorted(self.lib.items()) if S.kind(L) == "open" and st[k] == "read"}
