#include "mz.h"
#include "mz_strm.h"
#include "mz_zip.h"
#include "mz_zip_rw.h"
#include "view.h"
static uint8_t buf[MAXD+1];
int read_minizip_ng(const uint8_t *d, size_t n, view *v) {
  v->n = 0; void *r = mz_zip_reader_create(); if (!r) return 0;
  if (mz_zip_reader_open_buffer(r, (uint8_t *)d, (int32_t)n, 0) != MZ_OK) { mz_zip_reader_delete(&r); return 0; }
  int ok = 1, err = mz_zip_reader_goto_first_entry(r);
  while (err == MZ_OK) {
    mz_zip_file *info = NULL;
    if (mz_zip_reader_entry_get_info(r, &info) != MZ_OK || !info || !info->filename) { ok = 0; break; }
    if (mz_zip_reader_entry_open(r) != MZ_OK) { ok = 0; break; }
    size_t t = 0; int32_t k;
    while ((k = mz_zip_reader_entry_read(r, buf + t, (int32_t)(MAXD + 1 - t))) > 0) { t += k; if (t > MAXD) break; }
    mz_zip_reader_entry_close(r);
    if (k < 0 || t > MAXD) { ok = 0; break; }
    if (!add_ent(v, info->filename, buf, t)) { ok = 0; break; }
    err = mz_zip_reader_goto_next_entry(r);
  }
  if (err != MZ_OK && err != MZ_END_OF_LIST) ok = 0;
  mz_zip_reader_delete(&r); return ok;
}
