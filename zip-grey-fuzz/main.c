/* Give the same ZIP to libzip and minizip. abort() when both accept it but see different files. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <unistd.h>
#include "view.h"
int add_ent(view *v, const char *name, const uint8_t *b, size_t n) {
  size_t l = strlen(name);
  if (!l || l > 127 || v->n >= MAXE) return 0;
  for (size_t i = 0; i < l; i++) if (!isalnum((unsigned char)name[i]) && !strchr("._-/", name[i])) return 0; /* like the paper: ignore odd names */
  ent *e = &v->e[v->n++]; memset(e, 0, sizeof *e); memcpy(e->name, name, l);
  uint32_t h = 2166136261u; for (size_t i = 0; i < n; i++) h = (h ^ b[i]) * 16777619u;
  e->hash = h; e->size = n;
  for (size_t i = 0; i < n && i < 16; i++) e->head[i] = isprint(b[i]) ? b[i] : '?';
  return 1;
}
static int cmp(const void *a, const void *b) { return memcmp(a, b, sizeof(ent)); }
static view A, B;
static int check(const uint8_t *d, size_t n, int show) {
  int a = read_libzip(d, n, &A), b = read_minizip(d, n, &B);
  if (show) {
    printf("libzip:  %s", a ? "ACCEPT" : "REJECT"); if (a) for (int i = 0; i < A.n; i++) printf(" %s=%u:%s", A.e[i].name, A.e[i].size, A.e[i].head);
    printf("\nminizip: %s", b ? "ACCEPT" : "REJECT"); if (b) for (int i = 0; i < B.n; i++) printf(" %s=%u:%s", B.e[i].name, B.e[i].size, B.e[i].head);
    puts("");
  }
  if (!a || !b) return 0;
  if (A.n != B.n) return 1;
  qsort(A.e, A.n, sizeof(ent), cmp); qsort(B.e, B.n, sizeof(ent), cmp);
  return memcmp(A.e, B.e, A.n * sizeof(ent)) != 0;
}
#ifdef __AFL_FUZZ_TESTCASE_LEN
__AFL_FUZZ_INIT();
#endif
int main(int c, char **v) {
  if (c > 1) { for (int i = 1; i < c; i++) { static uint8_t b[1<<20]; FILE *f = fopen(v[i], "rb"); if (!f) return 2; size_t n = fread(b, 1, sizeof b, f); fclose(f);
      printf("%s\n", v[i]); printf("%s\n\n", check(b, n, 1) ? "DIFFERENT" : "same or rejected"); } return 0; }
#ifdef __AFL_FUZZ_TESTCASE_LEN
  __AFL_INIT(); unsigned char *b = __AFL_FUZZ_TESTCASE_BUF;
  while (__AFL_LOOP(1000)) if (check(b, __AFL_FUZZ_TESTCASE_LEN, 0)) abort();
#endif
  return 0;
}
