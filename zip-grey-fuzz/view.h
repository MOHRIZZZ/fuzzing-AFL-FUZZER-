#pragma once
#include <stdint.h>
#include <stddef.h>
#define MAXE 32
#define MAXD (1<<16)
typedef struct { char name[128]; uint32_t hash, size; char head[17]; } ent;
typedef struct { int n; ent e[MAXE]; } view;
/* return 1 = opened and read everything, 0 = rejected */
int read_libzip(const uint8_t *d, size_t n, view *v);
int read_minizip(const uint8_t *d, size_t n, view *v);
int read_libarchive(const uint8_t *d, size_t n, view *v);
int read_minizip_ng(const uint8_t *d, size_t n, view *v);
int read_zziplib(const uint8_t *d, size_t n, view *v);
int add_ent(view *v, const char *name, const uint8_t *buf, size_t n);
