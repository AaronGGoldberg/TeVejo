#!/usr/bin/env bash
# Sobe o TeVejo completo com um comando (Linux, macOS ou Git Bash).
#   ./scripts/rodar.sh          sobe banco, backend e frontend
#   ./scripts/rodar.sh demo     sobe e carrega os dados de demonstração
#   ./scripts/rodar.sh parar    para tudo (os dados do banco são mantidos)
set -euo pipefail
cd "$(dirname "$0")/.."

acao="${1:-subir}"
case "$acao" in
  subir|demo|parar) ;;
  *) echo "Uso: $0 [demo|parar]"; exit 1 ;;
esac

command -v docker >/dev/null || { echo "Docker não encontrado. Instale: https://docs.docker.com/get-docker/"; exit 1; }
docker info >/dev/null 2>&1 || { echo "O Docker não está respondendo. Inicie o Docker e rode de novo."; exit 1; }

if [ "$acao" = parar ]; then
  docker compose down
  exit
fi

# Primeira vez: cria o .env com chave e senha aleatórias. Um .env existente nunca é alterado.
if [ ! -e .env ]; then
  segredo() { od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }
  chave=$(segredo); senha=$(segredo)
  (umask 077; sed -e "s|^DJANGO_SECRET_KEY=.*|DJANGO_SECRET_KEY=$chave|" \
    -e "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=$senha|" .env.example > .env)
  echo "Arquivo .env criado com chave e senha aleatórias."
fi

docker compose up -d --build --wait || { echo "A aplicação não subiu. Veja o motivo com: docker compose logs"; exit 1; }

if [ "$acao" = demo ]; then
  docker compose exec -T -u app backend python manage.py popular_banco --confirm-production
fi

echo
echo "TeVejo no ar: https://localhost"
echo "O certificado é local: no aviso do navegador, clique em Avançado e continue."
echo "Para parar: ./scripts/rodar.sh parar"
