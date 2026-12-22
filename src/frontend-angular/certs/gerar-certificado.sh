#!/bin/sh
# Gera um certificado TLS autoassinado via OpenSSL para uso local/demonstração
# com o proxy reverso NGINX (HTTPS na porta 443).
#
# Uso:
#   ./gerar-certificado.sh [dominio] [dias]
# Exemplos:
#   ./gerar-certificado.sh
#   ./gerar-certificado.sh tevejo.local 365

set -eu

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
DOMAIN="${1:-localhost}"
DAYS="${2:-365}"
CERT_FILE="${SCRIPT_DIR}/server.crt"
KEY_FILE="${SCRIPT_DIR}/server.key"

SAN="DNS:localhost,IP:127.0.0.1"
if [ -n "$DOMAIN" ] && [ "$DOMAIN" != "localhost" ] && [ "$DOMAIN" != "127.0.0.1" ]; then
  case "$DOMAIN" in
    *[!0-9.]*) SAN="${SAN},DNS:${DOMAIN}" ;;
    *)         SAN="${SAN},IP:${DOMAIN}" ;;
  esac
fi

cd "$SCRIPT_DIR"

MSYS_NO_PATHCONV=1 openssl req -x509 -nodes -newkey rsa:2048 -sha256 \
  -days "$DAYS" \
  -keyout "server.key" \
  -out "server.crt" \
  -subj "/CN=${DOMAIN}/O=TeVejo/C=BR" \
  -addext "subjectAltName=${SAN}" \
  -addext "basicConstraints=critical,CA:FALSE" \
  -addext "keyUsage=critical,digitalSignature,keyEncipherment" \
  -addext "extendedKeyUsage=serverAuth"

chmod 600 "$KEY_FILE" || true
chmod 644 "$CERT_FILE" || true

echo "Certificado gerado com sucesso:"
echo "  Certificado: $CERT_FILE"
echo "  Chave:       $KEY_FILE"
echo "  SAN:         $SAN"
echo "  Validade:    $DAYS dias"
