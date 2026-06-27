#!/usr/bin/env bash
set -euo pipefail

echo "============================================"
echo " SecureTSN Certificate Generation"
echo "============================================"
echo ""

echo "[1/6] Creating directory structure..."
mkdir -p certs/untrusted

echo "  -> certs/ created"
echo "  -> certs/untrusted/ created"

echo "[2/6] Generating CA certificate..."
openssl req -x509 -newkey rsa:4096 -days 365 -nodes \
    -keyout certs/ca.key \
    -out certs/ca.crt \
    -subj "/C=DE/O=SecureTSN/CN=SecureTSN-Testbed-CA"

echo "  -> CA certificate: certs/ca.crt"
echo "  -> CA private key: certs/ca.key (Keep secret!)"

echo "[3/6] Generating server certificate (signed by CA)..."
openssl req -new -newkey rsa:2048 -nodes \
    -keyout certs/server.key \
    -out certs/server.csr \
    -subj "/C=DE/O=SecureTSN/CN=management-server"

openssl x509 -req \
    -in certs/server.csr \
    -CA certs/ca.crt \
    -CAkey certs/ca.key \
    -CAcreateserial \
    -out certs/server.crt \
    -days 365 \
    -extfile <(printf "subjectAltName=DNS:localhost,DNS:management-server,IP:127.0.0.1")

echo "  -> Server certificate: certs/server.crt"
echo "  -> Server private key: certs/server.key (Keep secret!)"

echo "[4/6] Generating client certificate (signed by CA)..."
openssl req -new -newkey rsa:2048 -nodes \
    -keyout certs/client.key \
    -out certs/client.csr \
    -subj "/C=DE/O=SecureTSN/CN=device-01"

openssl x509 -req \
    -in certs/client.csr \
    -CA certs/ca.crt \
    -CAkey certs/ca.key \
    -CAcreateserial \
    -out certs/client.crt \
    -days 365

echo "  -> Client certificate: certs/client.crt"
echo "  -> Client private key: certs/client.key (Keep secret!)"

echo "[5/6] Generating rogue certificate (NOT signed by our CA)..."
openssl req -x509 -newkey rsa:2048 -days 365 -nodes \
    -keyout certs/untrusted/rogue.key \
    -out certs/untrusted/rogue.crt \
    -subj "/C=DE/O=RogueInc/CN=rogue-device"

echo "  -> Rogue certificate: certs/untrusted/rogue.crt"
echo "  -> Rogue private key:  certs/untrusted/rogue.key"

echo "[6/6] Setting secure file permissions..."
chmod 600 certs/ca.key certs/server.key certs/client.key certs/untrusted/rogue.key
chmod 644 certs/ca.crt certs/server.crt certs/client.crt certs/untrusted/rogue.crt

echo ""
echo "Cleaning up temporary CSR files..."
rm -f certs/server.csr certs/client.csr certs/ca.srl

echo ""
echo "============================================"
echo " Certificate generation complete!"
echo "============================================"
echo ""
echo "Generated files:"
echo "  certs/ca.key                    - CA private key (SECRET)"
echo "  certs/ca.crt                    - CA certificate (public trust anchor)"
echo "  certs/server.key                - Server private key"
echo "  certs/server.crt                - Server certificate (signed by CA)"
echo "  certs/client.key                - Device private key"
echo "  certs/client.crt                - Device certificate (signed by CA)"
echo "  certs/untrusted/rogue.key       - Rogue private key"
echo "  certs/untrusted/rogue.crt       - Rogue certificate (self-signed, untrusted)"