"""Check the WORK1 letters in this folder from the files alone. Standard library only.

  python work1/check_work1.py

1. every letter reads VALID with the reading kit (kit/read_seed_from_text.py, written from SPEC.md alone);
2. each round letter's state is the sha256 of the round file it names, and its size matches;
3. prints the rounds covered on each server.
"""
import hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE)
RX = re.compile(r"srcx5 hourly round (\d+) on (aws|hetzner), (\d+) bytes, file (round_\d+\.json)$")

out = subprocess.run([sys.executable, os.path.join(TOP, "kit", "read_seed_from_text.py"), os.path.join(HERE, "letters.jsonl")],
                     capture_output=True, text=True).stdout
lines = [l for l in open(os.path.join(HERE, "letters.jsonl"), encoding="utf-8").read().splitlines() if l.strip()]
valid = sum(1 for v in out.splitlines() if v.strip() == "VALID")
ok, seen = 0, {"aws": [], "hetzner": []}
for line in lines:
    c = json.loads(line)["content"]; m = RX.match(str(c.get("of", "")))
    if not m: continue
    n, server, size, name = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
    b = open(os.path.join(HERE, "rounds", server, name), "rb").read()
    good = len(b) == size and "sha256:" + hashlib.sha256(b).hexdigest() == c["state"]
    ok += good; seen[server].append(n)
    if not good: print("MISMATCH", server, name)
rl = sum(len(v) for v in seen.values())
print(f"letters: {len(lines)}; VALID: {valid}; round letters whose file matches: {ok} of {rl}")
for s, v in seen.items():
    if v: print(f"  {s}: rounds {min(v)} to {max(v)} ({len(v)} files)")
sys.exit(0 if valid == len(lines) and ok == rl else 1)
