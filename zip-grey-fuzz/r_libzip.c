#include <zip.h>
#include "view.h"
static uint8_t buf[MAXD+1];
int read_libzip(const uint8_t *d, size_t n, view *v) {
  v->n = 0; zip_error_t er; zip_error_init(&er);
  zip_source_t *s = zip_source_buffer_create(d, n, 0, &er);
  if (!s) return 0;
  zip_t *z = zip_open_from_source(s, ZIP_RDONLY, &er);
  if (!z) { zip_source_free(s); zip_error_fini(&er); return 0; }
  int ok = 1; zip_int64_t c = zip_get_num_entries(z, 0);
  if (c > MAXE) ok = 0;
  for (zip_int64_t i = 0; ok && i < c; i++) {
    const char *nm = zip_get_name(z, i, 0);
    zip_file_t *f = nm ? zip_fopen_index(z, i, 0) : 0;
    if (!f) { ok = 0; break; }
    size_t t = 0; zip_int64_t r;
    while ((r = zip_fread(f, buf + t, MAXD + 1 - t)) > 0) { t += r; if (t > MAXD) break; }
    if (r < 0 || t > MAXD) ok = 0;
    if (zip_fclose(f)) ok = 0;
    if (ok) ok = add_ent(v, nm, buf, t);
  }
  zip_discard(z); zip_error_fini(&er); return ok;
}
