#!/usr/bin/env python3
"""KIT24: silence as the sign, in two stages, counted from an exact start (standard library only).

The first block carries `core.silence`: the heartbeat key, the start (unix seconds), the period length (seconds), and two stages:
stage 1 (after 12 silent periods by default): record, lineage and core; stage 2 (after 24): engines, code and C. Each stage has
its own key (from the master key) and its own shares, one per member, so stage 1 can open while stage 2 still waits.
- The line's heartbeat key signs a `heartbeat` letter for a period; any heartbeat resets the count; a stranger's does not count.
- Each member's software reads the current period from its own clock and the start in the first block, and releases its
  stage share (a `share` letter naming the stage) once the silence for that stage is reached.
- Every holder rebuilds a stage key from 4 shares of that stage with a person, a device and an agent among them, and opens
  that stage's groups. The time-locks stay the floor. Periods are counted, not dated: the start and length are the rule."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import seedc as S, opening as OP

def heartbeat(key, seed_id, period): return S.letter(key, {"kind": "heartbeat", "period": period}, [S.rel("seed", seed_id)])
def share_letter(member_key, seed_id, share, stage):
    return S.letter(member_key, {"kind": "share", "stage": stage, "share": {k: share[k] for k in ("member", "kind", "x", "y", "kind_key", "v")}}, [S.rel("seed", seed_id)])
def rule(node): return node.seed()["content"]["core"]["silence"]
def current_period(r, now_unix): return 0 if now_unix < r["start_unix"] else (now_unix - r["start_unix"]) // r["period_seconds"] + 1
def last_heartbeat(node):
    r = rule(node); hk = r.get("heartbeat_key"); st = node.read_all()
    ps = [L["content"].get("period") for k, L in node.lib.items() if S.kind(L) == "heartbeat" and st[k] == "read" and S.signer(L) == hk and type(L["content"].get("period")) is int]
    return max(ps) if ps else 0
def member_should_release(node, now_unix, stage):
    r = rule(node); after = [s for s in r["stages"] if s["stage"] == stage][0]["after_periods"]
    return current_period(r, now_unix) - last_heartbeat(node) >= after
def released(node, stage, members_now=None):
    """The stage key, rebuilt from the share letters every holder reads; or None."""
    r = rule(node); st = node.read_all(); pub = [s for s in r["stages"] if s["stage"] == stage][0]["together"]
    core = node.seed()["content"]["core"]
    members = members_now or {m["id"]: m["kind"] for m in core["continuation"]["members"]}
    shares = [L["content"]["share"] for k, L in sorted(node.lib.items()) if S.kind(L) == "share" and st[k] == "read" and L["content"].get("stage") == stage
              and S.signer(L) in members and isinstance(L["content"].get("share"), dict)
              and L["content"]["share"].get("member") == S.signer(L) and L["content"]["share"].get("kind") == members[S.signer(L)]]
    return OP.rebuild(shares, pub) if shares else None
def stage_groups(node, stage): return [s for s in rule(node)["stages"] if s["stage"] == stage][0]["groups"]
