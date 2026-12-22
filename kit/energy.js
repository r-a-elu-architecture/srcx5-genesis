// KIT24: the energy-state protocol's contracts, read in JavaScript (Node, standard library only).
// Prints sha256 over sorted lines 'contract id|outcome' (outcome 1, 0 or -), then the number of contracts and confirmed joules.
// The same reading as kit24/energy.py contracts() and `seek contracts` in C, for letters every holder reads.
const fs = require('fs'), crypto = require('crypto');
const Ls = fs.readFileSync(process.argv[2], 'utf8').split('\n').filter(x => x.trim()).map(x => JSON.parse(x));
const canon = o => JSON.stringify(Object.keys(o).sort().reduce((a, k) => (a[k] = o[k], a), {}));
const signer = L => crypto.createHash('sha256').update(canon({alg: L.signature.alg, pub: L.signature.pub})).digest('hex');
const by = k => Ls.filter(L => L.content && L.content.kind === k), byId = Object.fromEntries(Ls.map(L => [L.id, L]));
const isInt = v => Number.isSafeInteger(v);
function confirmed(reruns = 3, tol = 100) {
  const out = new Set(), rs = by('rerun');
  for (const J of by('joule')) { const c = J.content;
    if (!(isInt(c.saved) && c.saved === (c.baseline || 0) - (c.held || 0) && c.saved > 0)) continue;
    const agree = new Set(rs.filter(r => r.content.joule === J.id && signer(r) !== signer(J) && isInt(r.content.saved) && Math.abs(r.content.saved - c.saved) * 1000 <= tol * c.saved).map(signer));
    if (agree.size >= reruns) out.add(J.id); }
  return out; }
function saved(unit) { let s = 0; for (const j of [...confirmed()].sort()) if (byId[j].content.unit === unit) s += byId[j].content.saved; return s; }
function holds(eid) { const e = byId[eid]; if (!e || e.content.kind !== 'exchange') return false;
  const signed = new Set([signer(e), ...by('accept').filter(a => a.content.exchange === eid).map(signer)]);
  return (e.content.parties || []).every(p => signed.has(p)); }
function evaluate(c) { if (c.rule === 'joule_confirmed') return confirmed(c.reruns ?? 3, c.tolerance_permille ?? 100).has(c.joule);
  if (c.rule === 'exchange_holds') return holds(c.exchange); if (c.rule === 'saved_at_least') return saved(c.unit) >= c.amount; return null; }
const lines = by('condition').map(L => { const v = evaluate(L.content); return `${L.id}|${v === null ? '-' : v ? 1 : 0}`; }).sort((a, b) => a < b ? -1 : a > b ? 1 : 0);
console.log(crypto.createHash('sha256').update(lines.join('\n')).digest('hex') + ' ' + lines.length + ' ' + confirmed().size);
