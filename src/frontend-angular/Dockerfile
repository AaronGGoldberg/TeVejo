# Etapa 1: build de software (gera o bundle em dist/)
FROM node:24-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

RUN npm run build

# Etapa 2: build de ambiente (nginx servindo o bundle e fazendo proxy reverso da API)
FROM nginx:1.27-alpine

# OpenSSL usado para gerar certificado autoassinado quando ENABLE_HTTPS=true e
# nenhum certificado externo foi montado em /etc/nginx/certs/.
RUN apk add --no-cache openssl

# Endereço do backend. Pode ser trocado na subida do container
# (ex.: backend em outra máquina: BACKEND_HOST=10.0.1.20:8000).
ENV BACKEND_HOST=backend:8000
ENV BACKEND_SCHEME=http
ENV BACKEND_SERVER_NAME=backend

# Endereço do painel de administração (sem barras). É o mesmo nome de variável do backend
# (DJANGO_ADMIN_URL), então no Azure um valor só nas configurações do aplicativo vale
# para os dois containers. Troque por algo difícil de adivinhar.
ENV DJANGO_ADMIN_URL=admin

# Tentativas de login/cadastro por minuto, por IP (limite do nginx). Afrouxe só em
# ambiente de teste (CI); em produção mantenha baixo.
ENV LOGIN_RATE=60

# Header que traz o IP real de quem acessa (ver nginx-snippets/app.conf). Azure: X-Client-IP.
ENV REAL_IP_HEADER=X-Forwarded-For

# HTTPS terminado pelo próprio nginx:
# - false (padrão da imagem): ideal para Azure Container Apps, onde o ingresso já termina TLS.
# - true (padrão no docker-compose.yml): redireciona 80 -> 443 e serve TLS 1.2/1.3 na porta 443.
ENV ENABLE_HTTPS=false
ENV SSL_CERT_FILE=/etc/nginx/certs/server.crt
ENV SSL_KEY_FILE=/etc/nginx/certs/server.key
ENV SSL_DOMAIN=localhost
ENV SSL_DAYS=365

# Faz a imagem do nginx ler o DNS do /etc/resolv.conf e expor em
# NGINX_LOCAL_RESOLVERS (usado pela diretiva "resolver" em nginx-snippets/app.conf).
ENV NGINX_ENTRYPOINT_LOCAL_RESOLVERS=1

# A imagem do nginx roda /docker-entrypoint.d/*.sh em ordem:
#   15-local-resolvers.envsh -> define NGINX_LOCAL_RESOLVERS
#   18-configure-https.sh    -> escolhe server-http ou server-https e gera cert se preciso
#   20-envsubst-on-templates -> renderiza /etc/nginx/templates/**/*.template para /etc/nginx/conf.d/
RUN rm -f /etc/nginx/conf.d/default.conf \
    && mkdir -p /etc/nginx/templates/snippets /etc/nginx/templates-src /etc/nginx/snippets /etc/nginx/certs
COPY nginx.conf /etc/nginx/templates/default.conf.template
COPY nginx-snippets/app.conf /etc/nginx/templates/snippets/app.conf.template
COPY nginx-snippets/server-http.conf /etc/nginx/templates-src/server-http.conf.template
COPY nginx-snippets/server-https.conf /etc/nginx/templates-src/server-https.conf.template
# Trechos reaproveitados (headers de segurança e repasse ao Django).
COPY nginx-snippets/seguranca.conf /etc/nginx/snippets/seguranca.conf
COPY nginx-snippets/proxy.conf /etc/nginx/snippets/proxy.conf
COPY docker-entrypoint.d/18-configure-https.sh /docker-entrypoint.d/18-configure-https.sh
RUN sed -i 's/\r$//' /docker-entrypoint.d/18-configure-https.sh \
    && chmod +x /docker-entrypoint.d/18-configure-https.sh
COPY --from=build /app/dist/frontend-angular/browser /usr/share/nginx/html

EXPOSE 80 443

HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -qO- http://127.0.0.1/healthz || exit 1
