#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static const uint32_t K256[64] = {
 0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,
 0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
 0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,
 0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
 0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,
 0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
#define ROR(x,n) (((x)>>(n))|((x)<<(32-(n))))
static void sha256(const unsigned char *m, size_t len, char out[65]) {
  uint32_t h[8]={0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
  size_t total = ((len + 9 + 63) / 64) * 64; unsigned char blk[64];
  for (size_t off = 0; off < total; off += 64) {
    for (int i = 0; i < 64; i++) {
      size_t p = off + i; unsigned char c;
      if (p < len) c = m[p]; else if (p == len) c = 0x80;
      else if (p >= total - 8) c = (unsigned char)(((uint64_t)len * 8) >> (8 * (total - 1 - p))); else c = 0;
      blk[i] = c;
    }
    uint32_t w[64];
    for (int i = 0; i < 16; i++) w[i] = (uint32_t)blk[4*i]<<24 | (uint32_t)blk[4*i+1]<<16 | (uint32_t)blk[4*i+2]<<8 | blk[4*i+3];
    for (int i = 16; i < 64; i++) { uint32_t s0 = ROR(w[i-15],7)^ROR(w[i-15],18)^(w[i-15]>>3), s1 = ROR(w[i-2],17)^ROR(w[i-2],19)^(w[i-2]>>10); w[i] = w[i-16]+s0+w[i-7]+s1; }
    uint32_t a=h[0],b=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],hh=h[7];
    for (int i = 0; i < 64; i++) {
      uint32_t t1 = hh + (ROR(e,6)^ROR(e,11)^ROR(e,25)) + ((e&f)^(~e&g)) + K256[i] + w[i];
      uint32_t t2 = (ROR(a,2)^ROR(a,13)^ROR(a,22)) + ((a&b)^(a&c)^(b&c));
      hh=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
    }
    h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
  }
  for (int i = 0; i < 8; i++) sprintf(out + 8*i, "%08x", h[i]);
}

/* KIT24: the system that sees itself, in C (standard library only). Reads letters, one canonical JSON per line, and prints
   the counts fingerprint: sha256 over sorted lines 'id|above|below|across|deepest', the same as see.py and see.js.
   `seek contracts FILE` reads the energy-state protocol's contracts: the same outcome lines as energy.py and energy.js. */
typedef struct { char id[72]; int nup, *upv, ndn, cdn, *dnv; int seed; } Node;
static Node *N; static int n;
static const char *skipv(const char *p);
static const char *skips(const char *p) { p++; while (*p && *p != '"') { if (*p == '\\') p++; p++; } return p + 1; }
static const char *skipv(const char *p) {
  if (*p == '"') return skips(p);
  if (*p == '{' || *p == '[') { char o = *p, c = o == '{' ? '}' : ']'; int d = 0;
    for (;;) { if (*p == '"') { p = skips(p); continue; } if (*p == o) d++; else if (*p == c) { d--; if (!d) return p + 1; } p++; } }
  while (*p && *p != ',' && *p != '}' && *p != ']') p++; return p;
}
static void str(const char *p, char *out, int cap) { int i = 0; p++; while (*p && *p != '"' && i < cap - 1) out[i++] = *p++; out[i] = 0; }
static char (*tg)[72]; static int *tgc, tgn;
static int cmpid(const void *a, const void *b) { return strcmp(((Node*)a)->id, ((Node*)b)->id); }
static int find(const char *id) { int lo = 0, hi = n - 1; while (lo <= hi) { int m = (lo + hi) / 2, c = strcmp(N[m].id, id); if (!c) return m; if (c < 0) lo = m + 1; else hi = m - 1; } return -1; }
static int cmpint(const void *a, const void *b) { return *(int*)a - *(int*)b; }
static int cmpstr(const void *a, const void *b) { return strcmp(*(char**)a, *(char**)b); }
static int *dist, *q;
static int walk(int s, int dir, int *deep) { /* returns count; dir 0 up, 1 down */
  int h = 0, t = 0, cnt = 0; *deep = 0; for (int i = 0; i < n; i++) dist[i] = -1; dist[s] = 0; q[t++] = s;
  while (h < t) { int x = q[h++]; int m = dir ? N[x].ndn : N[x].nup; int *v = dir ? N[x].dnv : N[x].upv;
    for (int j = 0; j < m; j++) { int y = v[j]; if (dist[y] < 0) { dist[y] = dist[x] + 1; q[t++] = y; cnt++; if (dist[y] > *deep) *deep = dist[y]; } } }
  return cnt;
}

/* ---------------- KIT24 contracts: the energy-state protocol read in C ---------------- */
typedef struct { const char *id, *content, *sig; char kind[24], signer[65]; } Let;
static const char *oget(const char *obj, const char *key) {
  if (!obj || *obj != '{') return NULL; const char *p = obj + 1;
  while (*p && *p != '}') { char k[40]; str(p, k, 40); p = skips(p) + 1; if (!strcmp(k, key)) return p; p = skipv(p); if (*p == ',') p++; }
  return NULL; }
static int isint(const char *v) { if (!v) return 0; const char *p = v; if (*p == '-') p++; if (*p < '0' || *p > '9') return 0;
  while (*p >= '0' && *p <= '9') p++; return *p == ',' || *p == '}' || *p == ']'; }
static long long ival(const char *v) { return strtoll(v, NULL, 10); }
static int seq(const char *v, const char *s) { if (!v || *v != '"') return 0; size_t l = strlen(s); return !strncmp(v + 1, s, l) && v[1 + l] == '"'; }
static Let *LL; static int nl; static char (*IDS)[72];
static int confirmedc(int j, int reruns, long long tol) {
  const char *c = LL[j].content, *sv = oget(c, "saved"), *bv = oget(c, "baseline"), *hv = oget(c, "held");
  if (!isint(sv)) return 0; long long saved = ival(sv), b = bv && isint(bv) ? ival(bv) : 0, h = hv && isint(hv) ? ival(hv) : 0;
  if (saved != b - h || saved <= 0) return 0;
  char seen[64][65]; int ns = 0;
  for (int r = 0; r < nl; r++) { if (strcmp(LL[r].kind, "rerun")) continue; const char *rc = LL[r].content;
    if (!seq(oget(rc, "joule"), LL[j].id)) continue; if (!strcmp(LL[r].signer, LL[j].signer)) continue;
    const char *rs = oget(rc, "saved"); if (!isint(rs)) continue; __int128 d = (__int128)ival(rs) - saved; if (d < 0) d = -d;
    if (d * 1000 > (__int128)tol * saved) continue; int dup = 0; for (int k = 0; k < ns; k++) if (!strcmp(seen[k], LL[r].signer)) dup = 1;
    if (!dup && ns < 64) strcpy(seen[ns++], LL[r].signer); }
  return ns >= reruns; }
static int holdsc(const char *eid) {
  int e = -1; for (int i = 0; i < nl; i++) if (!strcmp(LL[i].kind, "exchange") && seq(eid, LL[i].id)) e = i;
  if (e < 0) return 0; const char *ps = oget(LL[e].content, "parties"); if (!ps || *ps != '[') return 0; const char *pe = skipv(ps), *p = ps + 1;
  while (p < pe - 1) { if (*p == '"') { char party[72]; str(p, party, 72); int ok = !strcmp(party, LL[e].signer);
      for (int a = 0; a < nl && !ok; a++) if (!strcmp(LL[a].kind, "accept") && seq(oget(LL[a].content, "exchange"), LL[e].id) && !strcmp(LL[a].signer, party)) ok = 1;
      if (!ok) return 0; p = skips(p); } else p++; }
  return 1; }
static int contracts_main(const char *path) {
  FILE *f = fopen(path, "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); fseek(f, 0, SEEK_SET);
  char *buf = malloc(sz + 1); if (fread(buf, 1, sz, f) != (size_t)sz) return 1; buf[sz] = 0; fclose(f);
  int cap = 1; for (long i = 0; i < sz; i++) if (buf[i] == '\n') cap++; LL = calloc(cap, sizeof(Let)); IDS = calloc(cap, sizeof(*IDS));
  for (char *line = strtok(buf, "\n"); line; line = strtok(NULL, "\n")) { if (*line != '{') continue; Let *L = &LL[nl];
    const char *idv = oget(line, "id"); str(idv, IDS[nl], 72); L->id = IDS[nl];
    L->content = oget(line, "content"); L->sig = oget(line, "signature"); const char *kv = L->content ? oget(L->content, "kind") : NULL;
    if (kv && *kv == '"') str(kv, L->kind, 24); else L->kind[0] = 0;
    if (L->sig) { char alg[32], pub[128], buf2[220]; str(oget(L->sig, "alg"), alg, 32); str(oget(L->sig, "pub"), pub, 128);
      sprintf(buf2, "{\"alg\":\"%s\",\"pub\":\"%s\"}", alg, pub); sha256((unsigned char*)buf2, strlen(buf2), L->signer); }
    nl++; }
  char **lines = malloc((nl + 1) * sizeof(char*)); int nc = 0, conf = 0; size_t total = 0;
  for (int j = 0; j < nl; j++) if (!strcmp(LL[j].kind, "joule") && confirmedc(j, 3, 100)) conf++;
  for (int i = 0; i < nl; i++) { if (strcmp(LL[i].kind, "condition")) continue; const char *c = LL[i].content, *r = oget(c, "rule"); char out = '-';
    if (seq(r, "joule_confirmed")) { const char *jv = oget(c, "joule"), *rv = oget(c, "reruns"), *tv = oget(c, "tolerance_permille"); out = '0';
      for (int j = 0; j < nl; j++) if (!strcmp(LL[j].kind, "joule") && seq(jv, LL[j].id) && confirmedc(j, rv && isint(rv) ? (int)ival(rv) : 3, tv && isint(tv) ? ival(tv) : 100)) out = '1'; }
    else if (seq(r, "exchange_holds")) out = holdsc(oget(c, "exchange")) ? '1' : '0';
    else if (seq(r, "saved_at_least")) { char unit[32]; str(oget(c, "unit"), unit, 32); long long sum = 0;
      for (int j = 0; j < nl; j++) if (!strcmp(LL[j].kind, "joule") && seq(oget(LL[j].content, "unit"), unit) && confirmedc(j, 3, 100)) sum += ival(oget(LL[j].content, "saved"));
      out = sum >= ival(oget(c, "amount")) ? '1' : '0'; }
    lines[nc] = malloc(80); sprintf(lines[nc], "%s|%c", LL[i].id, out); total += strlen(lines[nc]) + 1; nc++; }
  qsort(lines, nc, sizeof(char*), cmpstr); char *all = malloc(total + 1); size_t pos = 0;
  for (int k = 0; k < nc; k++) { size_t l = strlen(lines[k]); memcpy(all + pos, lines[k], l); pos += l; if (k < nc - 1) all[pos++] = '\n'; }
  char h[65]; sha256((unsigned char*)all, pos, h); printf("%s %d %d\n", h, nc, conf); return 0; }
int main(int argc, char **argv) {
  if (argc > 2 && !strcmp(argv[1], "contracts")) return contracts_main(argv[2]);
  FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); fseek(f, 0, SEEK_SET);
  char *buf = malloc(sz + 1); if (fread(buf, 1, sz, f) != (size_t)sz) return 1; buf[sz] = 0; fclose(f);
  int cap = 1; for (long i = 0; i < sz; i++) if (buf[i] == '\n') cap++;
  N = calloc(cap, sizeof(Node)); char (**raw) = malloc(cap * sizeof(char*)); int *rawn = calloc(cap, sizeof(int));
  char (*targets)[72] = malloc(sizeof(*targets) * 64 * (size_t)cap);
  for (char *line = strtok(buf, "\n"); line; line = strtok(NULL, "\n")) {
    if (*line != '{') continue; Node *nd = &N[n]; nd->seed = 1; rawn[n] = 0;
    const char *p = line + 1;
    while (*p && *p != '}') {
      char key[32]; str(p, key, 32); p = skips(p) + 1;            /* key and ':' */
      if (!strcmp(key, "id")) { str(p, nd->id, 72); p = skipv(p); }
      else if (!strcmp(key, "trace") && p[0] == '[') { const char *e = skipv(p); p++;
        while (p < e - 1) { if (*p == '{') { const char *oe = skipv(p); const char *r = p + 1;
            while (r < oe - 1) { char k2[32]; str(r, k2, 32); r = skips(r) + 1;
              if (!strcmp(k2, "target") && rawn[n] < 64) { str(r, targets[(size_t)n * 64 + rawn[n]], 72); rawn[n]++; nd->seed = 0; }
              r = skipv(r); if (*r == ',') r++; }
            p = oe; } else p++; }
        p = e; }
      else p = skipv(p);
      if (*p == ',') p++;
    }
    n++;
  }
  /* sort nodes by id, carrying their targets */
  int *ord = malloc(n * sizeof(int)); for (int i = 0; i < n; i++) ord[i] = i;
  Node *M = malloc(n * sizeof(Node)); for (int i = 0; i < n; i++) M[i] = N[i];
  for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (strcmp(M[ord[i]].id, M[ord[j]].id) > 0) { int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
  for (int i = 0; i < n; i++) N[i] = M[ord[i]];
  int gk = -1; for (int i = 0; i < n; i++) if (N[i].seed) gk = i;
  for (int i = 0; i < n; i++) { int o = ord[i]; N[i].upv = malloc(64 * sizeof(int)); N[i].nup = 0;
    for (int j = 0; j < rawn[o]; j++) { int x = find(targets[(size_t)o * 64 + j]); if (x < 0) continue; int dup = 0;
      for (int k = 0; k < N[i].nup; k++) if (N[i].upv[k] == x) dup = 1; if (!dup) N[i].upv[N[i].nup++] = x; }
    qsort(N[i].upv, N[i].nup, sizeof(int), cmpint); N[i].ndn = 0; N[i].cdn = 4; N[i].dnv = malloc(4 * sizeof(int)); }
  for (int i = 0; i < n; i++) for (int j = 0; j < N[i].nup; j++) { Node *p = &N[N[i].upv[j]];
    if (p->ndn == p->cdn) { p->cdn *= 2; p->dnv = realloc(p->dnv, p->cdn * sizeof(int)); } p->dnv[p->ndn++] = i; }
  dist = malloc(n * sizeof(int)); q = malloc(n * sizeof(int)); int *mark = calloc(n, sizeof(int));
  char **lines = malloc(n * sizeof(char*)); size_t total = 0;
  for (int k = 0; k < n; k++) {
    int deep, d2; int a = walk(k, 0, &deep); int b = walk(k, 1, &d2); int ac = 0, real = 0;
    for (int j = 0; j < N[k].nup; j++) if (N[k].upv[j] != gk) real++;
    if (real) { for (int i = 0; i < n; i++) mark[i] = 0;
      for (int j = 0; j < N[k].nup; j++) { int p = N[k].upv[j]; if (p == gk) continue; for (int c = 0; c < N[p].ndn; c++) { int x = N[p].dnv[c]; if (x != k && !mark[x]) { mark[x] = 1; ac++; } } } }
    else for (int x = 0; x < n; x++) { if (x == k || x == gk) continue; int r2 = 0; for (int j = 0; j < N[x].nup; j++) if (N[x].upv[j] != gk) r2++;
      if (r2) continue; if (N[x].nup != N[k].nup) continue; int same = 1; for (int j = 0; j < N[x].nup; j++) if (N[x].upv[j] != N[k].upv[j]) same = 0; if (same) ac++; }
    lines[k] = malloc(160); sprintf(lines[k], "%s|%d|%d|%d|%d", N[k].id, a, b, ac, deep); total += strlen(lines[k]) + 1;
  }
  qsort(lines, n, sizeof(char*), cmpstr);
  char *all = malloc(total + 1); size_t pos = 0;
  for (int k = 0; k < n; k++) { size_t l = strlen(lines[k]); memcpy(all + pos, lines[k], l); pos += l; if (k < n - 1) all[pos++] = '\n'; }
  char out[65]; sha256((unsigned char*)all, pos, out); printf("%s %d\n", out, n); return 0;
}
