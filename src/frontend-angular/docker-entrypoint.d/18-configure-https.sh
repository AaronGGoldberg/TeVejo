#!/bin/sh
set -eu

ENABLE_HTTPS_NORM=$(printf '%s' "${ENABLE_HTTPS:-false}" | tr '[:upper:]' '[:lower:]')
SSL_CERT_FILE="${SSL_CERT_FILE:-/etc/nginx/certs/server.crt}"
SSL_KEY_FILE="${SSL_KEY_FILE:-/etc/nginx/certs/server.key}"
SSL_DOMAIN="${SSL_DOMAIN:-localhost}"
SSL_DAYS="${SSL_DAYS:-365}"

mkdir -p /etc/nginx/templates/snippets

case "$ENABLE_HTTPS_NORM" in
  true|1|yes|on)
    if [ ! -e "$SSL_CERT_FILE" ] && [ ! -e "$SSL_KEY_FILE" ]; then
      umask 077
      echo "[https] Certificado nao encontrado em $SSL_CERT_FILE; gerando certificado autoassinado OpenSSL para '$SSL_DOMAIN'..."
      mkdir -p "$(dirname "$SSL_CERT_FILE")" "$(dirname "$SSL_KEY_FILE")"

      SAN="DNS:localhost,IP:127.0.0.1"
      if [ -n "$SSL_DOMAIN" ] && [ "$SSL_DOMAIN" != "localhost" ] && [ "$SSL_DOMAIN" != "127.0.0.1" ]; then
        case "$SSL_DOMAIN" in
          *[!0-9.]*) SAN="${SAN},DNS:${SSL_DOMAIN}" ;;
          *)         SAN="${SAN},IP:${SSL_DOMAIN}" ;;
        esac
      fi

      openssl req -x509 -nodes -newkey rsa:2048 -sha256 \
        -days "$SSL_DAYS" \
        -keyout "$SSL_KEY_FILE" \
        -out "$SSL_CERT_FILE" \
        -subj "/CN=${SSL_DOMAIN}/O=TeVejo/C=BR" \
        -addext "subjectAltName=${SAN}" \
        -addext "basicConstraints=critical,CA:FALSE" \
        -addext "keyUsage=critical,digitalSignature,keyEncipherment" \
        -addext "extendedKeyUsage=serverAuth"

      umask 022
      chmod 600 "$SSL_KEY_FILE" || true
      chmod 644 "$SSL_CERT_FILE" || true
      echo "[https] Certificado autoassinado gerado em $SSL_CERT_FILE (SAN: $SAN)."
    elif [ ! -s "$SSL_CERT_FILE" ] || [ ! -s "$SSL_KEY_FILE" ]; then
      echo "[https] Par TLS incompleto. Confira server.crt e server.key." >&2
      exit 1
    else
      echo "[https] Usando certificado SSL existente em $SSL_CERT_FILE."
    fi

    cp /etc/nginx/templates-src/server-https.conf.template /etc/nginx/templates/snippets/server.conf.template
    ;;
  *)
    echo "[https] Modo HTTP ativo (ENABLE_HTTPS=${ENABLE_HTTPS:-false})."
    cp /etc/nginx/templates-src/server-http.conf.template /etc/nginx/templates/snippets/server.conf.template
    ;;
esac
