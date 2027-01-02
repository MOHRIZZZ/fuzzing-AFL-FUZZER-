/* Same as main5.c but fork-mode stdin (no persistent loop) for reliable AFL runs. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <unistd.h>
#include <signal.h>
#include <setjmp.h>
#include <sys/time.h>
#include "view.h"
static sigjmp_buf JB;
static void on_alrm(int s){ (void)s; siglongjmp(JB, 1); }
static void watchdog(int on){ /* 300ms per-run cap so a looping parser cannot stall the fuzzer */
  struct itimerval t; t.it_interval.tv_sec=0; t.it_interval.tv_usec=0;
  t.it_value.tv_sec=0; t.it_value.tv_usec = on?300000:0; setitimer(ITIMER_REAL,&t,0);
}
int add_ent(view *v, const char *name, const uint8_t *b, size_t n) {
  size_t l = strlen(name);
  if (!l || l > 127 || v->n >= MAXE) return 0;
  for (size_t i = 0; i < l; i++) if (!isalnum((unsigned char)name[i]) && !strchr("._-/", name[i])) return 0;
  ent *e = &v->e[v->n++]; memset(e, 0, sizeof *e); memcpy(e->name, name, l);
  uint32_t h = 2166136261u; for (size_t i = 0; i < n; i++) h = (h ^ b[i]) * 16777619u;
  e->hash = h; e->size = n;
  for (size_t i = 0; i < n && i < 16; i++) e->head[i] = isprint(b[i]) ? b[i] : '?';
  return 1;
}
typedef int (*reader)(const uint8_t *, size_t, view *);
static const char *NAMES[] = {"libzip", "minizip", "libarchive", "minizip-ng", "zziplib"};
static reader RD[] = {read_libzip, read_minizip, read_libarchive, read_minizip_ng, read_zziplib};
#define NP 5
static view V[NP]; static int okf[NP];
static int cmpe(const void *a, const void *b) { return memcmp(a, b, sizeof(ent)); }
static int check(const uint8_t *d, size_t n, int show) {
  int acc = 0, first = -1, diff = 0;
  if (sigsetjmp(JB, 1)) { watchdog(0); return 0; }   /* a parser looped -> skip this input */
  watchdog(1);
  for (int i = 0; i < NP; i++) { okf[i] = RD[i](d, n, &V[i]); if (okf[i]) qsort(V[i].e, V[i].n, sizeof(ent), cmpe); }
  watchdog(0);
  if (show) for (int i = 0; i < NP; i++) {
    printf("%-11s %s", NAMES[i], okf[i] ? "ACCEPT" : "REJECT");
    if (okf[i]) for (int j = 0; j < V[i].n; j++) printf(" %s=%u:%s", V[i].e[j].name, V[i].e[j].size, V[i].e[j].head);
    puts("");
  }
  for (int i = 0; i < NP; i++) if (okf[i]) { acc++;
#ifdef BOTH_NONEMPTY
    if (V[i].n == 0) return 0;
#endif
    if (first < 0) first = i;
    else if (V[i].n != V[first].n || memcmp(V[i].e, V[first].e, V[i].n * sizeof(ent))) diff = 1;
  }
  return acc >= 2 && diff;
}
int main(int c, char **v) {
  signal(SIGALRM, on_alrm);
  if (c > 1) {
    for (int i = 1; i < c; i++) {
      static uint8_t b[1<<20]; FILE *f = fopen(v[i], "rb"); if (!f) return 2;
      size_t n = fread(b, 1, sizeof b, f); fclose(f); printf("%s\n", v[i]);
      printf("%s\n\n", check(b, n, 1) ? "DIFFERENT" : "same or too few accepted");
    }
    return 0;
  }
  static uint8_t buf[1<<20];
  size_t n = fread(buf, 1, sizeof buf, stdin);
  if (check(buf, n, 0)) abort();
  return 0;
}
