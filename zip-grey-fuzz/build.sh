set -e
cd "$(dirname "$0")"; export AFL_QUIET=1 CC=afl-clang-fast
cmake -S src/libzip -B b -DCMAKE_C_COMPILER=afl-clang-fast -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DENABLE_COMMONCRYPTO=OFF -DENABLE_GNUTLS=OFF -DENABLE_MBEDTLS=OFF -DENABLE_OPENSSL=OFF -DENABLE_BZIP2=OFF -DENABLE_LZMA=OFF -DENABLE_ZSTD=OFF -DBUILD_TOOLS=OFF -DBUILD_REGRESS=OFF -DBUILD_OSSFUZZ=OFF -DBUILD_EXAMPLES=OFF -DBUILD_DOC=OFF >/dev/null
cmake --build b -j4 >/dev/null
M=src/zlib/contrib/minizip
$CC -O2 -c main.c -o b/main.o
$CC -O2 -Isrc/libzip/lib -Ib -c r_libzip.c -o b/r1.o
$CC -O2 -I$M -Isrc/zlib -c r_minizip.c -o b/r2.o
$CC -O2 -w -I$M -c $M/unzip.c -o b/unzip.o
$CC -O2 -w -I$M -c $M/ioapi.c -o b/ioapi.o
$CC b/main.o b/r1.o b/r2.o b/unzip.o b/ioapi.o b/lib/libzip.a -lz -o zipdiff-grey
