#!/bin/sh
# Build all 5 ZIP libraries + the harness, instrumented with AFL++.
set -e
cd "$(dirname "$0")"
export AFL_QUIET=1 CC=afl-clang-fast CXX=afl-clang-fast++
[ -f b/lib/libzip.a ] || { cmake -S src/libzip -B b -DCMAKE_C_COMPILER=afl-clang-fast -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DENABLE_COMMONCRYPTO=OFF -DENABLE_GNUTLS=OFF -DENABLE_MBEDTLS=OFF -DENABLE_OPENSSL=OFF -DENABLE_BZIP2=OFF -DENABLE_LZMA=OFF -DENABLE_ZSTD=OFF -DBUILD_TOOLS=OFF -DBUILD_REGRESS=OFF -DBUILD_OSSFUZZ=OFF -DBUILD_EXAMPLES=OFF -DBUILD_DOC=OFF >/dev/null; cmake --build b -j4 >/dev/null; }
[ -f "$(find bla -name libarchive.a 2>/dev/null | head -1)" ] || { cmake -S src/libarchive -B bla -DCMAKE_C_COMPILER=afl-clang-fast -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DENABLE_ZLIB=ON -DENABLE_BZip2=OFF -DENABLE_LZMA=OFF -DENABLE_LZ4=OFF -DENABLE_ZSTD=OFF -DENABLE_OPENSSL=OFF -DENABLE_LIBB2=OFF -DENABLE_LIBXML2=OFF -DENABLE_EXPAT=OFF -DENABLE_NETTLE=OFF -DENABLE_ICONV=OFF -DENABLE_ACL=OFF -DENABLE_XATTR=OFF -DENABLE_TAR=OFF -DENABLE_CPIO=OFF -DENABLE_CAT=OFF -DENABLE_TEST=OFF -DENABLE_INSTALL=OFF >/dev/null; cmake --build bla -j4 --target archive_static >/dev/null; }
[ -f bmzng/libminizip-ng.a ] || { cmake -S src/minizip-ng -B bmzng -DCMAKE_C_COMPILER=afl-clang-fast -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DMZ_COMPAT=OFF -DMZ_ZLIB=ON -DMZ_BZIP2=OFF -DMZ_LZMA=OFF -DMZ_ZSTD=OFF -DMZ_PPMD=OFF -DMZ_PKCRYPT=OFF -DMZ_WZAES=OFF -DMZ_OPENSSL=OFF -DMZ_LIBCOMP=OFF -DMZ_FETCH_LIBS=OFF -DMZ_FORCE_FETCH_LIBS=OFF -DMZ_BUILD_TESTS=OFF -DMZ_BUILD_UNIT_TESTS=OFF >/dev/null; cmake --build bmzng -j4 >/dev/null; }
# zziplib: its test target may fail; we only need the mmapped static lib.
[ -f bzzip/zzip/libzzipmmapped.a ] || { cmake -S src/zziplib -B bzzip -DCMAKE_C_COMPILER=afl-clang-fast -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DZZIPMMAPPED=ON -DZZIPFSEEKO=OFF -DZZIPSDL=OFF -DZZIPWRAP=OFF -DZZIPTEST=OFF -DZZIPDOCS=OFF -DBUILDTESTS=OFF >/dev/null 2>&1; cmake --build bzzip -j4 >/dev/null 2>&1 || true; }
[ -f bzzip/zzip/libzzipmmapped.a ] || { echo "ERROR: zziplib lib not built"; exit 1; }
M=src/zlib/contrib/minizip
$CC -O2 -c main5.c -o b/main5.o
$CC -O2 -DBOTH_NONEMPTY -c main5.c -o b/main5s.o
$CC -O2 -Isrc/libzip/lib -Ib -c r_libzip.c -o b/r1.o
$CC -O2 -I$M -Isrc/zlib -c r_minizip.c -o b/r2.o
$CC -O2 -Isrc/libarchive/libarchive -c r_libarchive.c -o b/r3.o
$CC -O2 -Isrc/minizip-ng -Ibmzng -c r_minizip_ng.c -o b/r4.o
$CC -O2 -Isrc/zziplib -Ibzzip -c r_zziplib.c -o b/r5.o
[ -f b/unzip.o ] || $CC -O2 -w -I$M -c $M/unzip.c -o b/unzip.o
[ -f b/ioapi.o ] || $CC -O2 -w -I$M -c $M/ioapi.c -o b/ioapi.o
LA=$(find bla -name libarchive.a | head -1)
LIBS="b/lib/libzip.a $LA bmzng/libminizip-ng.a bzzip/zzip/libzzipmmapped.a bzzip/zzip/libzzip-0.a -lz"
$CC b/main5.o  b/r1.o b/r2.o b/r3.o b/r4.o b/r5.o b/unzip.o b/ioapi.o $LIBS -o zipdiff5
$CC b/main5s.o b/r1.o b/r2.o b/r3.o b/r4.o b/r5.o b/unzip.o b/ioapi.o $LIBS -o zipdiff5-strict
echo "built zipdiff5 and zipdiff5-strict (5 parsers)"

# Fork-mode harness with a per-run watchdog (reliable; used for the grey-vs-black comparison).
$CC -O2 -DBOTH_NONEMPTY -c main5f.c -o b/main5fs.o
$CC b/main5fs.o b/r1.o b/r2.o b/r3.o b/r4.o b/r5.o b/unzip.o b/ioapi.o $LIBS -o zipdiff5f-strict
echo "built zipdiff5f-strict (fork mode + watchdog)"
