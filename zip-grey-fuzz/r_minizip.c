#include <string.h>
#include "unzip.h"
#include "view.h"
static uint8_t buf[MAXD+1];
typedef struct { const uint8_t *d; uint64_t n, p; } mem;
static voidpf ZCALLBACK mo(voidpf o, const void *f, int m) { (void)f; (void)m; return o; }
static uLong ZCALLBACK mr(voidpf o, voidpf s, void *b, uLong n) { (void)o; mem *m = s; uint64_t l = m->p < m->n ? m->n - m->p : 0; if (n > l) n = l; memcpy(b, m->d + m->p, n); m->p += n; return n; }
static ZPOS64_T ZCALLBACK mt(voidpf o, voidpf s) { (void)o; return ((mem *)s)->p; }
static long ZCALLBACK ms(voidpf o, voidpf s, ZPOS64_T off, int w) { (void)o; mem *m = s; uint64_t p = w == 0 ? off : w == 1 ? m->p + off : m->n + off; if (p > INT64_MAX) return -1; m->p = p; return 0; }
static int ZCALLBACK mc(voidpf o, voidpf s) { (void)o; (void)s; return 0; }
int read_minizip(const uint8_t *d, size_t n, view *v) {
  v->n = 0; mem m = {d, n, 0};
  zlib_filefunc64_def io = {mo, mr, 0, mt, ms, mc, mc, &m};
  unzFile z = unzOpen2_64("x", &io); if (!z) return 0;
  unz_global_info64 g; int ok = unzGetGlobalInfo64(z, &g) == UNZ_OK && g.number_entry <= MAXE;
  for (ZPOS64_T i = 0; ok && i < g.number_entry; i++) {
    /* same loop as miniunz.c: trust number_entry, then go to next file */
    char nm[256]; unz_file_info64 fi;
    if (unzGetCurrentFileInfo64(z, &fi, nm, sizeof nm, 0, 0, 0, 0) != UNZ_OK || fi.size_filename >= sizeof nm) { ok = 0; break; }
    if (unzOpenCurrentFile(z) != UNZ_OK) { ok = 0; break; }
    size_t t = 0; int r;
    while ((r = unzReadCurrentFile(z, buf + t, MAXD + 1 - t)) > 0) { t += r; if (t > MAXD) break; }
    if (r < 0 || t > MAXD) ok = 0;
    if (unzCloseCurrentFile(z) != UNZ_OK) ok = 0;   /* CRC check */
    if (ok) ok = add_ent(v, nm, buf, t);
    if (ok && i + 1 < g.number_entry && unzGoToNextFile(z) != UNZ_OK) ok = 0;
  }
  unzClose(z); return ok;
}
