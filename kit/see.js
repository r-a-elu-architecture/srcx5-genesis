// KIT24: the system that sees itself, in JavaScript (Node, standard library only).
// Reads letters (one JSON per line), prints the counts fingerprint: sha256 over sorted lines 'id|above|below|across|deepest'.
// The same reading as kit24/see.py counts_fingerprint and kit24/seek.c, for letters every holder reads.
const fs = require('fs'), crypto = require('crypto');
const Ls = fs.readFileSync(process.argv[2], 'utf8').split('\n').filter(x => x.trim()).map(x => JSON.parse(x));
const keys = Ls.map(L => L.id).sort(), set = new Set(keys);
const up = {}, down = {}; let gk = null;
for (const L of Ls) { up[L.id] = [...new Set((L.trace || []).map(r => r.target).filter(t => set.has(t)))].sort(); down[L.id] = []; if (!(L.trace || []).length) gk = L.id; }
for (const k of keys) for (const p of up[k]) down[p].push(k);
function walk(s, nxt) { const d = new Map(); let fr = [s], depth = 0;
  while (fr.length) { depth++; const nw = []; for (const x of fr) for (const y of nxt[x]) if (!d.has(y)) { d.set(y, depth); nw.push(y); } fr = nw.sort(); } return d; }
const lines = [];
for (const k of keys) {
  const a = walk(k, up), b = walk(k, down); const real = up[k].filter(p => p !== gk); let ac;
  if (real.length) { const s = new Set(); for (const p of real) for (const c of down[p]) if (c !== k) s.add(c); ac = s.size; }
  else ac = keys.filter(x => x !== k && x !== gk && up[x].filter(p => p !== gk).length === 0 && JSON.stringify(up[x]) === JSON.stringify(up[k])).length;
  lines.push(`${k}|${a.size}|${b.size}|${ac}|${a.size ? Math.max(...a.values()) : 0}`);
}
lines.sort((x, y) => (x < y ? -1 : x > y ? 1 : 0));
console.log(crypto.createHash('sha256').update(lines.join('\n')).digest('hex') + ' ' + lines.length);
