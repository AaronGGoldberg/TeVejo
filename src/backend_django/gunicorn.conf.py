"""Configuração do Gunicorn, o servidor de produção do backend Django.

Fica atrás do nginx (proxy reverso com HTTPS): o cliente nunca fala direto com
o Gunicorn. O nginx termina o TLS e repassa as requisições por HTTP na rede
interna do Docker, mandando o protocolo original em X-Forwarded-Proto e o IP
real do cliente em X-Real-IP.

Os valores podem ser ajustados por variável de ambiente, sem rebuild da imagem:
    GUNICORN_WORKERS, GUNICORN_THREADS, GUNICORN_TIMEOUT, FORWARDED_ALLOW_IPS
"""

import os


def _env_int(nome, padrao):
    try:
        return int(os.getenv(nome, padrao))
    except ValueError:
        return padrao


# Porta interna: não é publicada no host (ver docker-compose.yml), só o nginx alcança.
bind = '0.0.0.0:8000'

# Processos (workers) e threads por processo. Cada worker é um processo Python
# independente; 3 cabem no limite de memória do container (mem_limit: 768m).
workers = _env_int('GUNICORN_WORKERS', 3)
threads = _env_int('GUNICORN_THREADS', 1)

# O master começa como root só para ajustar a pasta de mídias (ver Dockerfile);
# os workers, que atendem as requisições, rodam com o usuário sem privilégios.
user = 'app'
group = 'app'

# Requisição que passar disso é abortada e o worker é reiniciado.
timeout = _env_int('GUNICORN_TIMEOUT', 30)
# Tempo para terminar as requisições em andamento ao parar o container.
graceful_timeout = 30
# Conexões keep-alive vindas do nginx (proxy_http_version 1.1).
keepalive = 5

# Arquivo de batimento dos workers em memória: em Docker o /tmp pode ser
# lento (overlay) e travar o worker por engano.
worker_tmp_dir = '/dev/shm'

# Recicla cada worker depois de N requisições (com variação aleatória para não
# reiniciarem todos juntos): evita acúmulo de memória ao longo do tempo.
max_requests = 1000
max_requests_jitter = 100

# Limites de tamanho da linha e dos cabeçalhos da requisição.
limit_request_line = 4094
limit_request_fields = 50

# Atrás do proxy: o Gunicorn só confia em X-Forwarded-Proto vindo destes IPs.
# '*' é seguro aqui porque a porta 8000 não é exposta: só o nginx, na rede interna
# do Docker, consegue chegar ao backend (o IP dele muda a cada subida).
forwarded_allow_ips = os.getenv('FORWARDED_ALLOW_IPS', '*')

# Logs no stdout/stderr do container (docker compose logs backend).
accesslog = '-'
errorlog = '-'
loglevel = os.getenv('GUNICORN_LOGLEVEL', 'info')
# Log de acesso com o IP real do cliente (X-Real-IP do nginx), e não o IP do
# nginx, mais o protocolo original e o tempo de resposta em segundos.
access_log_format = (
    '%({x-real-ip}i)s "%(r)s" %(s)s %(b)s proto=%({x-forwarded-proto}i)s '
    'tempo=%(L)ss "%(a)s"'
)
