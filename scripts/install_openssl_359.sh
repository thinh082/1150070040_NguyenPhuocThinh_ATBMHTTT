#!/usr/bin/env bash
set -euo pipefail

echo "=== [1/4] Cai build-essential + perl ==="
apt-get update -qq
apt-get install -y -qq build-essential perl zlib1g-dev curl

echo "=== [2/4] Tai OpenSSL 3.5.9 ==="
WORKDIR=/tmp/openssl-build
rm -rf "$WORKDIR"
mkdir -p "$WORKDIR"
cd "$WORKDIR"
curl -fSL -o openssl-3.5.9.tar.gz https://github.com/openssl/openssl/releases/download/openssl-3.5.9/openssl-3.5.9.tar.gz
tar -xzf openssl-3.5.9.tar.gz
cd openssl-3.5.9

echo "=== [3/4] Bien dich OpenSSL 3.5.9 vao /opt/openssl-3.5 (dung $(nproc) core) ==="
./Configure --prefix=/opt/openssl-3.5 --openssldir=/opt/openssl-3.5/ssl '-Wl,-rpath,$(LIBRPATH)'
make -j"$(nproc)"

echo "=== [4/4] Cai dat (install_sw) & kiem tra ==="
make install_sw
/opt/openssl-3.5/bin/openssl version
rm -rf "$WORKDIR"
echo "=== HOAN TAT OpenSSL 3.5.9 ==="
