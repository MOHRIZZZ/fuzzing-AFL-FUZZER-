#!/bin/sh
# Install tools and get the two libraries. Run this once in a fresh Codespace.
set -e
sudo apt-get update
sudo apt-get install -y afl++ cmake clang zlib1g-dev git python3
mkdir -p src
[ -d src/zlib ]   || git clone --depth 1 --branch v1.3.1 https://github.com/madler/zlib src/zlib
[ -d src/libzip ] || git clone --depth 1 https://github.com/nih-at/libzip src/libzip
echo "setup done. now run: sh build.sh"
