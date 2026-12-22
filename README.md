# TeVejo

<img src="doc/imgs/logo.png" alt="Logo do TeVejo" />

O **TeVejo** é uma plataforma web para acolher, informar e conectar pessoas com TEA (Transtorno do Espectro Autista), famílias, cuidadores e educadores.

- **Informar:** conteúdos educacionais e guias visuais confiáveis sobre o TEA, revisados por curadores.
- **Conscientizar:** reduzir preconceitos e julgamentos, promovendo empatia.
- **Apoiar:** comunidades e encontros para desabafar, trocar experiências e encontrar suporte.

Projeto da disciplina **Prática de Desenvolvimento de Software (PDS)** — TADS/IFRN.

## Sumário

1. [Telas do site](#telas-do-site)
2. [Tecnologias](#tecnologias)
3. [Como rodar](#como-rodar)
4. [Estrutura do repositório](#estrutura-do-repositório)
5. [Testes](#testes)
6. [Documentação](#documentação)
7. [Equipe](#equipe)

## Telas do site

As gravações usam os dados fictícios de demonstração (`python manage.py popular_banco`).

### 1. Página inicial — visitante (CDU-028)

![Visitante conhecendo a página inicial](doc/imgs/pagina-inicial.gif)

### 2. Autocadastro e termo de consentimento (CDU-002, CDU-019 e CDU-026)

![Visitante criando a conta, aceitando o termo e recebendo o convite do guia](doc/imgs/cadastro.gif)

### 3. Login (CDU-001)

![Convivente entrando no sistema](doc/imgs/login.gif)

### 4. Conteúdos educacionais (CDU-003)

![Visitante buscando e abrindo um conteúdo educacional](doc/imgs/conteudos.gif)

### 5. Guias e rotinas visuais (CDU-033)

![Visitante abrindo um guia visual passo a passo](doc/imgs/guias.gif)

### 6. Participar de comunidade e interagir (CDU-006 e CDU-023)

![Convivente entrando em uma comunidade, curtindo e comentando](doc/imgs/comunidades.gif)

### 7. Postar na comunidade (CDU-007)

![Convivente publicando uma postagem](doc/imgs/postar.gif)

### 8. Criar comunidade (CDU-008)

![Convivente criando uma comunidade](doc/imgs/criar-comunidade.gif)

### 9. Encontros (CDU-005 e CDU-030)

![Convivente vendo os encontros e confirmando presença](doc/imgs/encontros.gif)

### 10. Mapa de serviços de saúde (CDU-009 e CDU-020)

![Convivente buscando serviços de saúde no mapa](doc/imgs/mapa.gif)

### 11. Acessibilidade (CDU-029)

![Visitante ajustando os recursos de acessibilidade](doc/imgs/acessibilidade.gif)

### 12. Central de ajuda (CDU-027)

![Visitante buscando nas perguntas frequentes](doc/imgs/ajuda.gif)

### 13. Sobre nós (CDU-035)

![Visitante conhecendo a página Sobre Nós](doc/imgs/sobre-nos.gif)

### 14. Perfil (CDU-018)

![Convivente vendo o próprio perfil](doc/imgs/perfil.gif)

## Tecnologias

| Camada | Tecnologias |
| :--- | :--- |
| Frontend | Angular 21, Tailwind CSS 4, Leaflet (OpenStreetMap), Vitest |
| Backend | Django e Django REST Framework, JWT (Simple JWT), django-axes |
| Banco de dados | PostgreSQL (produção) e SQLite (desenvolvimento) |
| Infraestrutura | Docker Compose, Kubernetes (K3s), nginx, Gunicorn, GitHub Actions, Docker Hub e Azure |
| Testes | Django `TestCase`/`APITestCase`, Vitest, Playwright, Locust e SonarQube |

## Como rodar

### Com um comando (projeto completo)

Só precisa do [Docker](https://www.docker.com/products/docker-desktop/) aberto. Na raiz do repositório:

| Sistema | Subir | Subir com dados de demonstração | Parar |
| :--- | :--- | :--- | :--- |
| Windows | `.\scripts\rodar.cmd` | `.\scripts\rodar.cmd demo` | `.\scripts\rodar.cmd parar` |
| Linux, macOS ou Git Bash | `./scripts/rodar.sh` | `./scripts/rodar.sh demo` | `./scripts/rodar.sh parar` |

Na primeira vez, o script cria o `.env` com chave e senha aleatórias (um `.env` existente não é alterado). Depois constrói as imagens, sobe banco, backend e frontend e espera tudo ficar saudável.

Acesse https://localhost (API em `/api`, admin em `/admin`). O certificado local é autoassinado e gera um aviso no navegador; detalhes no [guia de HTTPS](src/frontend-angular/certs/README.md). Para ver o Swagger em `/api/docs`, defina `DJANGO_EXPOSE_DOCS=True` no `.env`.

Para criar um superusuário: `docker compose exec backend python manage.py createsuperuser`.

Saúde dos serviços: `https://localhost/healthz` (nginx) e `https://localhost/api/health/` (backend + banco).

### Desenvolvimento local

Backend (SQLite, sem variáveis de ambiente):

```bash
cd src/backend_django
python -m venv .venv && .venv/Scripts/activate   # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createcachetable
python manage.py popular_banco                  # opcional: dados de demonstração
python manage.py runserver
```

Frontend (o `ng serve` encaminha `/api` e `/media` para `127.0.0.1:8000`):

```bash
cd src/frontend-angular
npm ci
npm start
```

Acesse http://localhost:4200.

> As migrations são versionadas. Ao alterar um model, rode `python manage.py makemigrations` e inclua o arquivo gerado no commit (o CI falha se faltar migration).

### No Kubernetes

Os manifestos ficam em [infra/k8s](infra/k8s/README.md). Um push na `main` que passe no CI publica as imagens no Docker Hub e dispara o deploy no cluster (`backend-ci.yml` e `frontend-ci.yml`). O deploy só roda se a variável de repositório `DEPLOY_K8S` for `true` e precisa de um runner self-hosted ligado na máquina do cluster. Sem a variável, ele é pulado.

Relatório e evidências da Tarefa 5: [doc/implantacao/kubernetes](doc/implantacao/kubernetes/relatorio-tarefa5.md).

### Em produção no Azure

O workflow `.github/workflows/cd-azure.yml` é disparado por uma tag semântica:

```bash
git tag v1.0.0 && git push origin v1.0.0
```

1. **Estágio 1:** build das imagens, stack completa no runner, teste ponta a ponta (Playwright) e push de `tevejo-backend:vX.Y.Z` e `tevejo-frontend:vX.Y.Z` no Docker Hub.
2. **Estágio 2:** atualiza o backend e o frontend no Azure Container Apps e confere a versão e a saúde na URL pública.

Relatório técnico: [doc/implantacao/relatorio-cd.md](doc/implantacao/relatorio-cd.md).

## Estrutura do repositório

```text
.github/        workflows de CI/CD e modelos de issue
doc/            documentação (índice em doc/README.md)
infra/
  azure/        configuração do App Service (pipeline anterior)
  k8s/          manifestos e scripts do Kubernetes
legado/         primeira versão do site (Django com templates), só para consulta
scripts/        comando único para rodar o projeto
src/
  backend_django/     API (Django REST Framework)
  frontend-angular/   site (Angular + nginx)
testes/
  carga/        teste de carga (Locust)
  e2e/          teste ponta a ponta (Playwright)
docker-compose.yml    aplicação completa em containers
.env.example          modelo das variáveis de ambiente
```

## Testes

| Conjunto | Comando | Resultado (04/12/2026) |
| :--- | :--- | :--- |
| Backend (unitários e de API) | `cd src/backend_django && python manage.py test` | 318 testes, todos aprovados (1 falha esperada documentada) |
| Frontend (Vitest) | `cd src/frontend-angular && npm test -- --watch=false` | 107 testes em 26 arquivos, todos aprovados |
| Ponta a ponta (Playwright) | `cd testes/e2e && npm ci && npx playwright install chromium && npm test` | Roda nos workflows HTTPS local e CD do Azure |
| Carga (Locust) | ver [testes/carga/README.md](testes/carga/README.md) | Rodadas com 50 e 150 usuários |

Casos de teste, cobertura, relatórios de cada integrante e avaliações de usabilidade: [doc/testes/README.md](doc/testes/README.md).

## Documentação

- [Índice de toda a documentação](doc/README.md) — gestão, requisitos, casos de uso, arquitetura, testes e implantação.
- [Modelo de casos de uso](doc/cdu/cdu.md) — os 35 casos de uso e a situação de cada um.
- [Acessibilidade: como usar e testar](doc/acessibilidade/README.md)
- [Segurança](doc/seguranca/README.md)
- [Guia do desenvolvedor](doc/guia-ds/guia.md)

## Equipe

| Integrante | E-mail | Discord |
| :--- | :--- | :--- |
| Lorrany Fagundes | lorrany.c@escolar.ifrn.edu.br | loranih |
| Fernando Yuri | fernando.yuri@escolar.ifrn.edu.br | yukeera |
| Ramon Couto | couto.s@escolar.ifrn.edu.br | hajikt |
| Aaron Goldberg | aaron.goldberg@escolar.ifrn.edu.br | aarongoldberg. |
| João Pedro | magalhaes.joao@escolar.ifrn.edu.br | joaodantas15 |
| Manoel Pinto Junior | — | — |

**Reuniões:** segunda-feira às 22h30 (Discord) e quinta-feira às 16h30 (IFRN).
