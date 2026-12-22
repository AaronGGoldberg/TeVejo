# Relatório Técnico – Pipeline de CD do TeVejo (Azure)

**URL pública:** https://tevejo-frontend.kindstone-a54c75e1.northcentralus.azurecontainerapps.io/ · **Versão implantada:** v1.1.1

> **Atualização (21/12/2026):** as seções abaixo descrevem a versão com o Azure App Service. O pipeline atual (`.github/workflows/cd-azure.yml`) entra no Azure por OIDC e atualiza as imagens no **Azure Container Apps**. A implantação em Kubernetes está no [relatório da Tarefa 5](kubernetes/relatorio-tarefa5.md).

## 1. Arquitetura da aplicação

```
 Usuário ──HTTPS──► Azure App Service (Linux, plano B1, modo Docker Compose)
                    │  o App Service termina o TLS e só encaminha para a porta 80
                    │
                    │  ┌──────────────────────────┐
                    └─►│ frontend  nginx + Angular │  único serviço exposto
                       │ /             → SPA       │
                       │ /api /admin /media ───────┼──► backend:8000
                       └──────────────────────────┘          │
                                     ┌───────────────────────▼──┐
                                     │ backend  Django REST +   │── volume "media"
                                     │ gunicorn (JWT)           │
                                     └───────────────────────┬──┘
                                     ┌───────────────────────▼──┐
                                     │ db  postgres:16-alpine   │── volume nomeado "db_data"
                                     └──────────────────────────┘
 Imagens: Docker Hub  <usuario>/tevejo-frontend:v1.1.1 · <usuario>/tevejo-backend:v1.1.1
```

- **Frontend**: Angular 21 compilado num estágio Node e servido por nginx, que também é o proxy reverso.
- **Backend**: API REST (Django REST Framework). Exemplos: `GET/POST /api/conteudos/conteudo-educacional/`,
  `DELETE /api/conteudos/conteudo-educacional/{id}/`, `GET /api/comunidades/`.
  `GET /api/health/` faz `SELECT 1` no banco e devolve a versão da imagem.
- **Banco**: PostgreSQL 16 em container próprio, com volume nomeado `db_data`.

## 2. Estratégia de rede e isolamento

- Cada serviço tem sua própria imagem e container. Só o **frontend** publica porta (80); o App Service
  encaminha a ele todo o tráfego HTTPS. Backend (8000) e Postgres (5432) ficam na rede interna do compose,
  alcançados apenas pelo nome do serviço (`backend`, `db`) — não há rota da internet até eles.
- Uma única origem pública: o nginx encaminha `/api` ao backend, então não há CORS em produção.
  O cabeçalho `X-Forwarded-Proto: https` do App Service é repassado ao Django (`SECURE_PROXY_SSL_HEADER`).
- O nginx resolve o nome `backend` a cada requisição (`resolver` + variável), porque o App Service não
  respeita `depends_on` e o frontend pode subir antes do backend.
- Segredos fora do código e da imagem: `.env` local (no `.gitignore`, com `.env.example` versionado);
  no Azure, *Configurações de aplicativo* do App Service, preenchidas pelo pipeline a partir dos
  **GitHub Secrets**. O compose do App Service não contém nenhuma senha.
- `DJANGO_DEBUG=False`, `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` restritos ao domínio `azurewebsites.net` do app.

## 3. Pipeline de Release (GitHub Actions – `.github/workflows/cd-azure.yml`)

1. **Gatilho**: `git push` de uma tag `vX.Y.Z` (ou execução manual informando uma tag já publicada, para rollback).
2. **Conexões** (equivalentes às Service Connections): *GitHub Secrets* `DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN`
   (registro) e `AZURE_CREDENTIALS` (service principal com papel *Contributor* só no grupo `rg-tevejo`).
3. **Estágio 1 – build, teste e publicação**: `docker compose build` → `up --wait` (healthchecks dos 3 serviços)
   → teste ponta a ponta com **Playwright** → push no Docker Hub com a tag semântica (nunca `latest`).
4. **Estágio 2 – implantação** (só roda se o estágio 1 passar): gera o compose com a tag da release →
   `az webapp config appsettings set` (segredos) → `az webapp config container set` (compose) →
   espera `/api/health/` responder **com a versão nova** → Playwright contra a URL pública.

## 4. Dificuldades e soluções

| Dificuldade | Solução |
|---|---|
| O App Service ignora `build`, `env_file`, `depends_on` e `healthcheck` do compose | Compose próprio para o Azure (`infra/azure/docker-compose.azure.yml`) só com imagens publicadas; segredos nas configurações de aplicativo |
| Frontend subia antes do backend e o nginx falhava com `host not found in upstream "backend"` | `resolver` do Docker + `proxy_pass` com variável: o nome é resolvido na requisição, não na subida |
| Backend tentava o `migrate` antes do Postgres aceitar conexões | Comando `manage.py aguardar_banco` antes do `migrate` |
| O Release "passava" enquanto o App Service ainda servia a versão antiga | `/api/health/` passou a informar a versão da imagem; o teste de fumaça espera a versão da release |
| Primeira subida demora (download de 3 imagens + criação do banco) | `WEBSITES_CONTAINER_START_TIME_LIMIT=900` e espera de até 15 min no teste de fumaça |
| <completar com o que acontecer no deploy real, ex.: permissão para criar o service principal, região bloqueada na assinatura> | <solução aplicada> |

**Limitação conhecida:** o volume `db_data` fica no host do App Service; se o Azure mover o app de máquina,
os dados podem se perder. Em produção real o banco iria para o *Azure Database for PostgreSQL*, trocando só
`POSTGRES_HOST` nas configurações do app.
