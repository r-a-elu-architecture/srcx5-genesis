'use strict';
// Reader for letters of form rsos-seed/1, written from GUIDE.txt alone.
// Node built-ins only (crypto, fs).
const crypto = require('crypto');
const fs = require('fs');

const MAX_SAFE = 9007199254740991n; // 2^53-1
const MAX_DEPTH = 1000;             // choice: nesting deeper than this is a FAULT at that path

// ---------------------------------------------------------------- JSON parser
// Strict RFC 8259 parser that sees the source text of every number.
// Records the first fault (text order) of: a number outside point 1, a duplicate key,
// a string with a lone surrogate (not encodable as UTF-8), nesting too deep.
class SyntaxFault extends Error {}

function pathJoin(path, key) {
  return typeof key === 'number' ? path + '[' + key + ']' : (path === '' ? key : path + '.' + key);
}

function parseJSON(text) {
  let i = 0;
  let fault = null; // first value fault path
  const n = text.length;
  const ws = () => { while (i < n) { const c = text.charCodeAt(i); if (c === 0x20 || c === 0x09 || c === 0x0a || c === 0x0d) i++; else break; } };
  const fail = () => { throw new SyntaxFault('syntax at ' + i); };
  const noteFault = (p) => { if (fault === null) fault = p; };

  function hasLoneSurrogate(s) {
    for (let k = 0; k < s.length; k++) {
      const c = s.charCodeAt(k);
      if (c >= 0xd800 && c <= 0xdbff) {
        const d = s.charCodeAt(k + 1);
        if (d >= 0xdc00 && d <= 0xdfff) { k++; continue; }
        return true;
      }
      if (c >= 0xdc00 && c <= 0xdfff) return true;
    }
    return false;
  }

  function parseString() {
    if (text[i] !== '"') fail();
    i++;
    let out = '';
    let start = i;
    for (;;) {
      if (i >= n) fail();
      const c = text.charCodeAt(i);
      if (c === 0x22) { out += text.slice(start, i); i++; return out; }
      if (c < 0x20) fail();
      if (c === 0x5c) {
        out += text.slice(start, i);
        i++;
        const e = text[i];
        switch (e) {
          case '"': out += '"'; break;
          case '\\': out += '\\'; break;
          case '/': out += '/'; break;
          case 'b': out += '\b'; break;
          case 'f': out += '\f'; break;
          case 'n': out += '\n'; break;
          case 'r': out += '\r'; break;
          case 't': out += '\t'; break;
          case 'u': {
            const h = text.slice(i + 1, i + 5);
            if (!/^[0-9a-fA-F]{4}$/.test(h)) fail();
            out += String.fromCharCode(parseInt(h, 16));
            i += 4;
            break;
          }
          default: fail();
        }
        i++;
        start = i;
      } else i++;
    }
  }

  function parseNumber(path) {
    const m = /^-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?/.exec(text.slice(i, i + 400));
    if (!m) fail();
    // a number longer than the window: take the full JSON number token
    let raw = m[0];
    if (raw.length === 400 || (i + raw.length < n && /[0-9.eE+-]/.test(text[i + raw.length]))) {
      const m2 = /-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?/y;
      m2.lastIndex = i;
      const r = m2.exec(text);
      if (!r) fail();
      raw = r[0];
    }
    i += raw.length;
    // point 1: integer in plain decimal, within +-(2^53-1). Choice: "-0" is a fault (not plain canonical decimal).
    if (!/^-?(0|[1-9][0-9]*)$/.test(raw) || raw === '-0') { noteFault(path); return 0; }
    const b = BigInt(raw);
    if (b > MAX_SAFE || b < -MAX_SAFE) { noteFault(path); return 0; }
    return Number(b);
  }

  function parseValue(path, depth) {
    ws();
    if (i >= n) fail();
    const c = text[i];
    if (c === '{' || c === '[') {
      if (depth >= MAX_DEPTH) noteFault(path);
    }
    if (c === '{') {
      i++;
      const obj = Object.create(null);
      const seen = new Set();
      ws();
      if (text[i] === '}') { i++; return obj; }
      for (;;) {
        ws();
        const k = parseString();
        const p = pathJoin(path, k);
        if (hasLoneSurrogate(k)) noteFault(p);
        if (seen.has(k)) noteFault(p); // choice: duplicate key is a FAULT at that key's path
        seen.add(k);
        ws();
        if (text[i] !== ':') fail();
        i++;
        obj[k] = parseValue(p, depth + 1);
        ws();
        if (text[i] === ',') { i++; continue; }
        if (text[i] === '}') { i++; return obj; }
        fail();
      }
    }
    if (c === '[') {
      i++;
      const arr = [];
      ws();
      if (text[i] === ']') { i++; return arr; }
      for (;;) {
        arr.push(parseValue(pathJoin(path, arr.length), depth + 1));
        ws();
        if (text[i] === ',') { i++; continue; }
        if (text[i] === ']') { i++; return arr; }
        fail();
      }
    }
    if (c === '"') { const s = parseString(); if (hasLoneSurrogate(s)) noteFault(path); return s; }
    if (text.startsWith('true', i)) { i += 4; return true; }
    if (text.startsWith('false', i)) { i += 5; return false; }
    if (text.startsWith('null', i)) { i += 4; return null; }
    if (c === '-' || (c >= '0' && c <= '9')) return parseNumber(path);
    fail();
  }

  const value = parseValue('', 0);
  ws();
  if (i !== n) fail();
  return { value, fault };
}

// ---------------------------------------------------------------- canonical bytes
function cmpCodePoint(a, b) {
  // compare strings by Unicode code point (not UTF-16 code unit)
  const ia = a[Symbol.iterator](), ib = b[Symbol.iterator]();
  for (;;) {
    const x = ia.next(), y = ib.next();
    if (x.done) return y.done ? 0 : -1;
    if (y.done) return 1;
    const cx = x.value.codePointAt(0), cy = y.value.codePointAt(0);
    if (cx !== cy) return cx < cy ? -1 : 1;
  }
}

function canonStr(s) {
  let out = '"';
  for (let k = 0; k < s.length; k++) {
    const c = s.charCodeAt(k);
    if (c === 0x22) out += '\\"';
    else if (c === 0x5c) out += '\\\\';
    else if (c < 0x20) {
      if (c === 0x08) out += '\\b';
      else if (c === 0x0c) out += '\\f';
      else if (c === 0x0a) out += '\\n';
      else if (c === 0x0d) out += '\\r';
      else if (c === 0x09) out += '\\t';
      else out += '\\u00' + c.toString(16).padStart(2, '0');
    } else out += s[k];
  }
  return out + '"';
}

function canon(v) {
  if (v === null) return 'null';
  if (v === true) return 'true';
  if (v === false) return 'false';
  if (typeof v === 'number') {
    if (!Number.isSafeInteger(v) || Object.is(v, -0)) throw new Error('number outside point 1');
    return String(v);
  }
  if (typeof v === 'string') return canonStr(v);
  if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';
  if (typeof v === 'object') {
    const keys = Object.keys(v).sort(cmpCodePoint);
    return '{' + keys.map(k => canonStr(k) + ':' + canon(v[k])).join(',') + '}';
  }
  throw new Error('not JSON');
}
const canonBytes = (v) => Buffer.from(canon(v), 'utf8');
function without(obj, ...drop) {
  const o = Object.create(null);
  for (const k of Object.keys(obj)) if (!drop.includes(k)) o[k] = obj[k];
  return o;
}

// ---------------------------------------------------------------- BLAKE2b (RFC 7693)
const B2_IV = [
  0x6a09e667f3bcc908n, 0xbb67ae8584caa73bn, 0x3c6ef372fe94f82bn, 0xa54ff53a5f1d36f1n,
  0x510e527fade682d1n, 0x9b05688c2b3e6c1fn, 0x1f83d9abfb41bd6bn, 0x5be0cd19137e2179n];
const B2_SIGMA = [
  [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
  [14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3],
  [11, 8, 12, 0, 5, 2, 15, 13, 10, 14, 3, 6, 7, 1, 9, 4],
  [7, 9, 3, 1, 13, 12, 11, 14, 2, 6, 5, 10, 4, 0, 15, 8],
  [9, 0, 5, 7, 2, 4, 10, 15, 14, 1, 11, 12, 6, 8, 3, 13],
  [2, 12, 6, 10, 0, 11, 8, 3, 4, 13, 7, 5, 15, 14, 1, 9],
  [12, 5, 1, 15, 14, 13, 4, 10, 0, 7, 6, 3, 9, 2, 8, 11],
  [13, 11, 7, 14, 12, 1, 3, 9, 5, 0, 15, 4, 8, 6, 2, 10],
  [6, 15, 14, 9, 11, 3, 0, 8, 12, 2, 13, 7, 1, 4, 10, 5],
  [10, 2, 8, 4, 7, 6, 1, 5, 15, 11, 9, 14, 3, 12, 13, 0]];
const M64 = (1n << 64n) - 1n;
const rotr = (x, r) => ((x >> r) | (x << (64n - r))) & M64;

function blake2b(data, outlen = 32, key = Buffer.alloc(0)) {
  const h = B2_IV.slice();
  h[0] ^= 0x01010000n ^ (BigInt(key.length) << 8n) ^ BigInt(outlen);
  let t = 0n;
  const compress = (block, last) => {
    const m = [];
    for (let k = 0; k < 16; k++) m.push(block.readBigUInt64LE(k * 8));
    const v = h.concat(B2_IV);
    v[12] ^= t & M64; v[13] ^= (t >> 64n) & M64;
    if (last) v[14] ^= M64;
    const G = (a, b, c, d, x, y) => {
      v[a] = (v[a] + v[b] + x) & M64; v[d] = rotr(v[d] ^ v[a], 32n);
      v[c] = (v[c] + v[d]) & M64;     v[b] = rotr(v[b] ^ v[c], 24n);
      v[a] = (v[a] + v[b] + y) & M64; v[d] = rotr(v[d] ^ v[a], 16n);
      v[c] = (v[c] + v[d]) & M64;     v[b] = rotr(v[b] ^ v[c], 63n);
    };
    for (let r = 0; r < 12; r++) {
      const s = B2_SIGMA[r % 10];
      G(0, 4, 8, 12, m[s[0]], m[s[1]]); G(1, 5, 9, 13, m[s[2]], m[s[3]]);
      G(2, 6, 10, 14, m[s[4]], m[s[5]]); G(3, 7, 11, 15, m[s[6]], m[s[7]]);
      G(0, 5, 10, 15, m[s[8]], m[s[9]]); G(1, 6, 11, 12, m[s[10]], m[s[11]]);
      G(2, 7, 8, 13, m[s[12]], m[s[13]]); G(3, 4, 9, 14, m[s[14]], m[s[15]]);
    }
    for (let k = 0; k < 8; k++) h[k] ^= v[k] ^ v[k + 8];
  };
  let input = data;
  if (key.length) { const kb = Buffer.alloc(128); key.copy(kb); input = Buffer.concat([kb, data]); }
  let off = 0;
  while (input.length - off > 128) { t += 128n; compress(input.subarray(off, off + 128), false); off += 128; }
  const lastBlock = Buffer.alloc(128);
  input.copy(lastBlock, 0, off);
  t += BigInt(input.length - off);
  compress(lastBlock, true);
  const out = Buffer.alloc(64);
  for (let k = 0; k < 8; k++) out.writeBigUInt64LE(h[k], k * 8);
  return out.subarray(0, outlen);
}

function blake2bSelfTest() {
  const ok = [
    blake2b(Buffer.from('abc'), 64).toString('hex') ===
      'ba80a53f981c4d0d6a2797b69f12f6e94c212f14685ac4b74b12bb6fdbffa2d17d87c5392aab792dc252d5de4533cc9518d38aa8dbf1925ab92386edd4009923',
    blake2b(Buffer.alloc(0), 32).toString('hex') === '0e5751c026e543b2e8ab2eb06099daa1d1e5df47778f7787faab45cdf12fe3a8',
    blake2b(Buffer.from('abc'), 32).toString('hex') === 'bddd813c634239723171ef3fee98579b94964e3bb1cb3e427262c8c068d52319',
  ];
  // cross-check the 512-bit variant against Node's own blake2b512 on several lengths (block boundaries)
  for (const len of [0, 1, 127, 128, 129, 255, 256, 257, 1000]) {
    const d = Buffer.alloc(len, 0).map((_, k) => (k * 7 + 3) & 255);
    ok.push(blake2b(d, 64).equals(crypto.createHash('blake2b512').update(d).digest()));
  }
  return ok.every(Boolean);
}

function hashHex(alg, bytes) {
  if (alg === 'sha256') return crypto.createHash('sha256').update(bytes).digest('hex');
  if (alg === 'sha3-256') return crypto.createHash('sha3-256').update(bytes).digest('hex');
  if (alg === 'blake2b-256') return blake2b(bytes, 32).toString('hex');
  throw new Error('unknown hash ' + alg);
}

// ---------------------------------------------------------------- Ed25519 whole-identity check
const P = (1n << 255n) - 19n;
const L = (1n << 252n) + 27742317777372353535851937790883648493n;
const mod = (a) => { const r = a % P; return r < 0n ? r + P : r; };
function powmod(b, e) { let r = 1n; b = mod(b); while (e > 0n) { if (e & 1n) r = r * b % P; b = b * b % P; e >>= 1n; } return r; }
const inv = (a) => powmod(a, P - 2n);
const D = mod(-121665n * inv(121666n));
const SQRT_M1 = powmod(2n, (P - 1n) / 4n);

function decodePoint(buf) {
  if (buf.length !== 32) return null;
  let y = 0n;
  for (let k = 31; k >= 0; k--) y = (y << 8n) | BigInt(buf[k]);
  const sign = y >> 255n;
  y &= (1n << 255n) - 1n;
  if (y >= P) return null; // non-canonical encoding
  const u = mod(y * y - 1n), v = mod(D * y * y + 1n);
  let x = mod(u * powmod(v, 3n) * powmod(u * powmod(v, 7n), (P - 5n) / 8n));
  const vx2 = mod(v * x * x);
  if (vx2 === u) { /* ok */ } else if (vx2 === mod(-u)) x = mod(x * SQRT_M1); else return null;
  if (x === 0n && sign === 1n) return null;
  if ((x & 1n) !== sign) x = P - x;
  return [x, y, 1n, mod(x * y)]; // extended coordinates
}
function ptAdd(p1, p2) {
  const [X1, Y1, Z1, T1] = p1, [X2, Y2, Z2, T2] = p2;
  const A = mod((Y1 - X1) * (Y2 - X2)), B = mod((Y1 + X1) * (Y2 + X2));
  const C = mod(2n * T1 * T2 * D), Dd = mod(2n * Z1 * Z2);
  const E = B - A, F = Dd - C, G = Dd + C, H = B + A;
  return [mod(E * F), mod(G * H), mod(F * G), mod(E * H)];
}
function ptMul(s, p) {
  let r = [0n, 1n, 1n, 0n];
  let q = p;
  while (s > 0n) { if (s & 1n) r = ptAdd(r, q); q = ptAdd(q, q); s >>= 1n; }
  return r;
}
const isIdentity = (p) => mod(p[0]) === 0n && mod(p[1] - p[2]) === 0n;

// whole identity: a valid canonical point, not the identity, and [L]P = identity
// (so P lies in the prime-order subgroup; small-order and mixed-order points fail because L mod 8 = 5).
function wholeIdentity(pubBytes) {
  const p = decodePoint(pubBytes);
  if (!p) return false;
  if (isIdentity(p)) return false;
  return isIdentity(ptMul(L, p));
}

// ---------------------------------------------------------------- base64url (with padding), strict
function b64urlDecode(s) {
  if (typeof s !== 'string' || s.length % 4 !== 0 || !/^[A-Za-z0-9_-]*(={0,2})$/.test(s)) return null;
  const buf = Buffer.from(s, 'base64url');
  if (b64urlEncode(buf) !== s) return null; // rejects non-canonical trailing bits / wrong padding
  return buf;
}
function b64urlEncode(buf) {
  const s = buf.toString('base64url');
  return s + '='.repeat((4 - (s.length % 4)) % 4);
}

const SPKI_PREFIX = Buffer.from('302a300506032b6570032100', 'hex');
function ed25519Verify(pubText, sigText, msg) {
  const pub = b64urlDecode(pubText), sig = b64urlDecode(sigText);
  if (!pub || !sig || pub.length !== 32 || sig.length !== 64) return false;
  if (!wholeIdentity(pub)) return false;
  try {
    const key = crypto.createPublicKey({ key: Buffer.concat([SPKI_PREFIX, pub]), format: 'der', type: 'spki' });
    return crypto.verify(null, msg, key, sig);
  } catch (e) { return false; }
}

// ---------------------------------------------------------------- verdict
const ID_RE = /^(sha256|sha3-256|blake2b-256):([0-9a-f]{64})$/;
const NAME_RE = /^[a-z0-9][a-z0-9._-]{0,63}$/;
const FIELDS = ['content', 'id', 'seed', 'signature', 'trace'];
const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
const sha256hex = (b) => crypto.createHash('sha256').update(b).digest('hex');

function capsuleVerdict(L) {
  if (typeof L.hash !== 'string' || sha256hex(canonBytes(without(L, 'hash'))) !== L.hash) return 'FAULT hash';
  if (has(L, 'pub') || has(L, 'sig')) {
    const signed = Object.create(null);
    if (has(L, 'kind')) signed.kind = L.kind;
    if (has(L, 'body')) signed.body = L.body;
    if (!ed25519Verify(L.pub, L.sig, canonBytes(signed))) return 'FAULT signature.sig';
  }
  return 'EARLIER FORM capsule';
}

function srcx5Verdict(L) {
  if (L.srcx5 !== '0.1') return 'AWAITING READER srcx5/' + (typeof L.srcx5 === 'string' ? L.srcx5 : canon(L.srcx5));
  if (typeof L.id !== 'string' || sha256hex(canonBytes(without(L, 'id'))) !== L.id) return 'FAULT id';
  const s = L.signature;
  if (!isObj(s) || s.alg !== 'ed25519' || typeof s.pub !== 'string' || typeof s.agent !== 'string' || typeof s.sig !== 'string')
    return 'FAULT signature.sig';
  if (s.agent !== sha256hex(Buffer.from(s.pub, 'utf8')).slice(0, 16)) return 'FAULT signature.sig';
  if (!ed25519Verify(s.pub, s.sig, canonBytes(without(L, 'id', 'signature')))) return 'FAULT signature.sig';
  return 'EARLIER FORM srcx5/0.1';
}

function traceOk(L) {
  const t = L.trace;
  if (!Array.isArray(t)) return false;
  let seedRel = 0;
  for (const r of t) {
    if (!isObj(r)) return false;
    if (typeof r.type !== 'string' || !NAME_RE.test(r.type)) return false;
    if (typeof r.target !== 'string' || !ID_RE.test(r.target)) return false;
    if (r.type === 'seed') seedRel++;
  }
  // choice: the seed itself is a letter with content.kind "seed" and no "seed" relation;
  // every other letter has exactly one relation of type "seed".
  const isSeedItself = seedRel === 0 && isObj(L.content) && L.content.kind === 'seed';
  return isSeedItself || seedRel === 1;
}

function verdict(input) {
  let L;
  if (typeof input === 'string' || Buffer.isBuffer(input)) {
    const text = typeof input === 'string' ? input : input.toString('utf8');
    let r;
    try { r = parseJSON(text); } catch (e) { return 'FAULT'; } // not JSON at all: FAULT at the root (empty path)
    if (!isObj(r.value)) return 'FAULT';
    if (r.fault !== null) return r.fault === '' ? 'FAULT' : 'FAULT ' + r.fault;
    L = r.value;
  } else {
    // an already-parsed value: fractions written as 1.0 can no longer be seen; check what is visible.
    if (!isObj(input)) return 'FAULT';
    const bad = (v, p) => {
      if (typeof v === 'number') return (Number.isSafeInteger(v) && !Object.is(v, -0)) ? null : p;
      if (Array.isArray(v)) { for (let k = 0; k < v.length; k++) { const f = bad(v[k], pathJoin(p, k)); if (f !== null) return f; } return null; }
      if (isObj(v)) { for (const k of Object.keys(v)) { const f = bad(v[k], pathJoin(p, k)); if (f !== null) return f; } return null; }
      return null;
    };
    const f = bad(input, '');
    if (f !== null) return 'FAULT ' + f;
    L = input;
  }
  // (b) earlier forms
  if (has(L, 'srcx5')) return srcx5Verdict(L);
  if (has(L, 'hash') && !has(L, 'seed')) return capsuleVerdict(L);
  // (c) id
  if (typeof L.id !== 'string') return 'FAULT id';
  const m = ID_RE.exec(L.id);
  if (!m) return 'FAULT id';
  if (hashHex(m[1], canonBytes(without(L, 'id'))) !== m[2]) return 'FAULT id';
  // (d) seed form (choice: a missing seed field falls to (e))
  if (has(L, 'seed') && L.seed !== 'rsos-seed/1')
    return 'LATER FORM ' + (typeof L.seed === 'string' ? L.seed : canon(L.seed));
  // (e) fields
  const bad = [];
  for (const f of FIELDS) if (!has(L, f)) bad.push(f);
  for (const k of Object.keys(L)) if (!FIELDS.includes(k)) bad.push(k);
  if (bad.length) return 'FAULT ' + bad.sort(cmpCodePoint)[0];
  // (f) trace
  if (!traceOk(L)) return 'FAULT trace';
  // (g) content
  if (!isObj(L.content)) return 'FAULT content';
  // (h) signature shape
  const s = L.signature;
  if (!isObj(s) || Object.keys(s).length !== 3 || !has(s, 'alg') || !has(s, 'pub') || !has(s, 'sig') ||
      typeof s.alg !== 'string' || typeof s.pub !== 'string' || typeof s.sig !== 'string' || !NAME_RE.test(s.alg))
    return 'FAULT signature';
  // (i) algorithm
  if (s.alg !== 'ed25519') return 'AWAITING READER ' + s.alg;
  // (j) signature
  if (!ed25519Verify(s.pub, s.sig, canonBytes(without(L, 'id', 'signature')))) return 'FAULT signature.sig';
  return 'VALID';
}

// ---------------------------------------------------------------- self-tests of point 1 and BLAKE2b
function selfTests() {
  const res = [];
  res.push(['sha256("abc")', sha256hex(Buffer.from('abc')) === 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad']);
  res.push(['canonical {"b":1,"a":[2,"x"]}', canon(parseJSON('{"b":1,"a":[2,"x"]}').value) === '{"a":[2,"x"],"b":1}']);
  res.push(['base64url("hello")', b64urlEncode(Buffer.from('hello')) === 'aGVsbG8=']);
  res.push(['blake2b vectors', blake2bSelfTest()]);
  return res;
}

function main() {
  const file = process.argv[2];
  if (!file) { console.error('usage: node reader.js SEED.json | FILE.jsonl'); process.exit(2); }
  const tests = selfTests();
  const failed = tests.filter(t => !t[1]);
  if (failed.length) { for (const t of failed) console.error('SELF-TEST FAILED: ' + t[0]); process.exit(3); }
  const text = fs.readFileSync(file, 'utf8');
  if (file.endsWith('.jsonl')) {
    // choice: blank lines are skipped; a final newline does not make an extra line
    for (const line of text.split('\n')) {
      const l = line.endsWith('\r') ? line.slice(0, -1) : line;
      if (l.trim() === '') continue;
      console.log(verdict(l));
    }
    return;
  }
  const v = verdict(text);
  console.log('seed letter: ' + v);
  let ok = v === 'VALID';
  let parsed = null;
  try { parsed = parseJSON(text).value; } catch (e) { /* none */ }
  const ex = parsed && isObj(parsed.content) && Array.isArray(parsed.content.examples) ? parsed.content.examples : [];
  let matched = 0;
  ex.forEach((e, k) => {
    const got = isObj(e) && typeof e.text === 'string' ? verdict(e.text) : 'FAULT';
    const exp = isObj(e) ? e.verdict : undefined;
    const same = got === exp;
    if (same) matched++;
    console.log(`example ${k}: expected ${exp} | computed ${got} | ${same ? 'MATCH' : 'MISMATCH'}`);
  });
  console.log(`examples computed as stated: ${matched}/${ex.length}`);
  if (!ok || matched !== ex.length || ex.length === 0) process.exit(1);
  process.exit(0);
}

if (require.main === module) main(); else module.exports = { verdict };
