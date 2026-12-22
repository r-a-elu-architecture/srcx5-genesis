/* seedk: the device kernel of the seed (form rsos-seed/1), C standard library only.
   It does three things, the same on every device: check a letter's identity (sha256 id), keep it, pass on what is new.
   Input: one letter per line, in canonical bytes (guide point 1). Output per line:
     VALID-ID <id>   identity holds, new: kept and forwarded (written to the forward file)
     DUP <id>        identity holds, already held: nothing forwarded
     AWAITING READER <alg>   an id in sha3-256 or blake2b-256: held for a larger holder
     FAULT id        the id does not match the bytes, or the letter is not in canonical form
   Signatures are read by larger holders (the seed's readers); a device keeps and forwards by identity.
   Usage: seedk FORWARD_FILE < letters.jsonl */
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

/* the held set: ids already kept (open addressing) */
#define CAP 1024        /* ids a small device holds at once; a larger holder keeps more */
static char held[CAP][96];
static int seen(const char *id) {
  uint32_t x = 2166136261u; for (const char *p = id; *p; p++) x = (x ^ (unsigned char)*p) * 16777619u;
  for (uint32_t i = 0; i < CAP; i++) { char *s = held[(x + i) % CAP];
    if (!s[0]) { strncpy(s, id, 95); return 0; } if (!strcmp(s, id)) return 1; }
  return 1;
}

int main(int argc, char **argv) {
  FILE *fwd = argc > 1 ? fopen(argv[1], "wb") : NULL;
  size_t cap = 1 << 16; char *line = malloc(cap); unsigned char *buf = malloc(cap);
  int c; size_t n;
  for (;;) {
    n = 0;
    while ((c = getchar()) != EOF && c != '\n') { if (n + 1 >= cap) { cap *= 2; line = realloc(line, cap); buf = realloc(buf, cap); } line[n++] = (char)c; }
    if (n == 0 && c == EOF) break;
    if (n && line[n-1] == '\r') n--;
    line[n] = 0;
    if (n == 0) { if (c == EOF) break; continue; }
    /* the top-level id sits between content and seed in canonical bytes: ,"id":"<id>","seed":"rsos-seed/1","signature": */
    const char *tail = "\",\"seed\":\"rsos-seed/1\",\"signature\":";
    char *t = NULL, *p = line;
    while ((p = strstr(p, tail))) { t = p; p++; }
    char *idstart = NULL;
    if (t) { for (char *q = t - 1; q > line + 6; q--) if (strncmp(q - 6, ",\"id\":\"", 7) == 0) { idstart = q + 1; break; } }
    if (!t || !idstart || strncmp(line, "{\"content\":", 11) != 0) { printf("FAULT id\n"); if (c == EOF) break; continue; }
    size_t idlen = (size_t)(t - idstart); char id[96];
    if (idlen >= sizeof id) { printf("FAULT id\n"); if (c == EOF) break; continue; }
    memcpy(id, idstart, idlen); id[idlen] = 0;
    if (strncmp(id, "sha256:", 7) != 0) {
      char alg[32] = {0}; char *colon = strchr(id, ':'); size_t al = colon ? (size_t)(colon - id) : 0;
      if (colon && al < sizeof alg && (!strncmp(id, "sha3-256:", 9) || !strncmp(id, "blake2b-256:", 12))) { memcpy(alg, id, al); printf("AWAITING READER %s\n", alg); }
      else printf("FAULT id\n");
      if (c == EOF) break;
      continue;
    }
    /* canonical bytes without id: remove `"id":"<id>",` (the comma before it stays as the separator after content) */
    size_t pre = (size_t)(idstart - 6 - line);          /* position of `"id":"` */
    size_t cut = 6 + idlen + 2;                           /* `"id":"` + id + `",` */
    memcpy(buf, line, pre); memcpy(buf + pre, line + pre + cut, n - pre - cut);
    char hex[65]; sha256(buf, n - cut, hex);
    if (strcmp(hex, id + 7) != 0) { printf("FAULT id\n"); if (c == EOF) break; continue; }
    if (seen(id)) printf("DUP %s\n", id);
    else { printf("VALID-ID %s\n", id); if (fwd) { fwrite(line, 1, n, fwd); fputc('\n', fwd); } }
    if (c == EOF) break;
  }
  if (fwd) fclose(fwd);
  return 0;
}
