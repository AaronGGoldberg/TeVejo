FROM python:3.12-slim

# Versão da imagem (tag semântica), exposta em /api/health/ para o pipeline
# conferir que a versão implantada é a nova.
ARG APP_VERSION=dev

# HOME=/app: os workers do gunicorn rodam como o usuário "app" (sem privilégios), mas herdam o
# HOME do root (/root). Com o banco exigindo SSL (ex.: Azure Database for PostgreSQL), o driver
# procura o certificado de cliente em $HOME/.postgresql/ e falha com "Permission denied".
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_DEBUG=False \
    APP_VERSION=${APP_VERSION} \
    HOME=/app

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Usuário sem privilégios: os processos que atendem as requisições rodam com ele
# (o gunicorn começa como root só para ajustar a pasta de mídias e depois troca).
RUN addgroup --system --gid 1000 app && adduser --system --uid 1000 --ingroup app --home /app --no-create-home app \
    && mkdir -p /app/media && chown -R app:app /app/media

# Arquivos estáticos do admin servidos pelo WhiteNoise. O collectstatic carrega as
# configurações de produção, que exigem chave forte: esta é descartável, só do build,
# e NÃO é a chave usada em execução.
RUN DJANGO_SECRET_KEY="chave-descartavel-so-para-o-build-do-collectstatic-0123456789" \
    python manage.py collectstatic --noinput

EXPOSE 8000

# Saúde do container: API de pé e banco respondendo (ver principal/views.py).
HEALTHCHECK --interval=15s --timeout=5s --start-period=40s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8000/api/health/', headers={'Host': 'localhost'}), timeout=4)" || exit 1

# 1) espera o Postgres  2) aplica migrations  3) cria a tabela de cache (limites de login)
# 4) tenta acertar a dona da pasta de mídias (volumes do Azure Files não aceitam chown: não é fatal)
# 5) sobe o gunicorn (servidor de produção) com a configuração de gunicorn.conf.py:
#    workers sem privilégios, limites do pedido, tempo máximo e logs com o IP real.
CMD ["sh", "-c", "python manage.py aguardar_banco && python manage.py migrate --noinput && python manage.py createcachetable && (chown -R app:app /app/media || true) && gunicorn config.wsgi:application --config gunicorn.conf.py"]
