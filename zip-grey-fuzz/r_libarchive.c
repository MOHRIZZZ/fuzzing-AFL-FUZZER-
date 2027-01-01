#include <archive.h>
#include <archive_entry.h>
#include "view.h"
static uint8_t buf[MAXD+1];
int read_libarchive(const uint8_t *d, size_t n, view *v) {
  v->n = 0;
  struct archive *a = archive_read_new();
  archive_read_support_format_zip(a);           /* ZIP only, no misbidding */
  if (archive_read_open_memory(a, (void *)d, n) != ARCHIVE_OK) { archive_read_free(a); return 0; }
  struct archive_entry *e; int ok = 1;
  for (;;) {
    int r = archive_read_next_header(a, &e);
    if (r == ARCHIVE_EOF) break;
    if (r < ARCHIVE_WARN) { ok = 0; break; }
    const char *nm = archive_entry_pathname(e);
    if (!nm) { ok = 0; break; }
    size_t t = 0; la_ssize_t k;
    while ((k = archive_read_data(a, buf + t, MAXD + 1 - t)) > 0) { t += k; if (t > MAXD) break; }
    if (k < 0 || t > MAXD) { ok = 0; break; }
    if (v->n >= MAXE) { ok = 0; break; }
    if (!add_ent(v, nm, buf, t)) { ok = 0; break; }
  }
  archive_read_free(a);
  return ok;
}
