#include <stdlib.h>
#include <zzip/mmapped.h>
#include "view.h"
static uint8_t buf[MAXD+1];
int read_zziplib(const uint8_t *d, size_t n, view *v) {
  v->n = 0;
  ZZIP_DISK *disk = zzip_disk_buffer((void *)d, n);
  if (!disk) return 0;
  int ok = 1;
  for (ZZIP_DISK_ENTRY *e = zzip_disk_findfirst(disk); e; e = zzip_disk_findnext(disk, e)) {
    char *nm = zzip_disk_entry_strdup_name(disk, e);
    if (!nm) { ok = 0; break; }
    ZZIP_DISK_FILE *f = zzip_disk_entry_fopen(disk, e);
    if (!f) { free(nm); ok = 0; break; }
    size_t t = 0; zzip_ssize_t k;
    while ((k = zzip_disk_fread(buf + t, 1, MAXD + 1 - t, f)) > 0) { t += k; if (t > MAXD) break; }
    zzip_disk_fclose(f);
    int good = (k >= 0 && t <= MAXD && add_ent(v, nm, buf, t));
    free(nm);
    if (!good) { ok = 0; break; }
  }
  zzip_disk_close(disk); return ok;
}
