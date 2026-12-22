# Pipeline de CD – TeVejo no Azure App Service

> **Histórico.** Este guia descreve o primeiro pipeline, guardado em [cd-app-service-antigo.yml](cd-app-service-antigo.yml). O pipeline em uso (`.github/workflows/cd-azure.yml`) implanta no **Azure Container Apps**.

Pipeline: **GitHub Actions** (`.github/workflows/cd-azure.yml`) · Registro: **Docker Hub** ·
Destino: **Azure App Service (Web App for Containers, modo Docker Compose)**

```
 git tag v1.0.0 ──► GitHub Actions "CD - Azure App Service"
                     Estágio 1: build → stack completa no runner → Playwright → push :v1.0.0 no Docker Hub
                     Estágio 2: compose da versão → App Service → confere /api/health/ → Playwright na URL pública
                                                                     │
 Azure App Service (Linux, plano B1) ◄───────────────────────────────┘
   https://<app>.azurewebsites.net ─► frontend (nginx :80) ─► backend:8000 ─► db:5432
```

| Arquivo | Para quê |
|---|---|
| `.github/workflows/cd-azure.yml` | O pipeline (2 estágios). O estágio 2 só roda depois que o Azure estiver configurado |
| `infra/azure/docker-compose.azure.yml` | Compose que o App Service executa (3 serviços, volume nomeado `db_data`). O pipeline troca `__DOCKERHUB_USERNAME__` e `__TAG__` |
| `testes/e2e/` | Teste ponta a ponta (Playwright): navegador → nginx → Django → Postgres |

> O modo Docker Compose do App Service funciona até **31/03/2027** (depois a Microsoft recomenda "sidecars").
> Para a atividade ele atende.

---

## Parte 1 – Equipe (já dá para fazer, sem o Azure)

1. **Secrets do repositório** — *GitHub → tads-cnat/tevejo → Settings → Secrets and variables → Actions → New repository secret*
   (precisa ser admin do repositório):

   | Secret | Valor |
   |---|---|
   | `DOCKERHUB_USERNAME` | usuário do Docker Hub (talvez já exista, é usado pelo CI) |
   | `DOCKERHUB_TOKEN` | Docker Hub → *Account settings → Personal access tokens* → **Read & Write** |
   | `DJANGO_SECRET_KEY` | chave longa aleatória: `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
   | `POSTGRES_PASSWORD` | senha forte, sem espaços. **Não troque depois do 1º deploy** (o banco guarda a senha da 1ª subida) |

2. **Publicar a versão** (na branch `cd-azure`, ou na `main` depois do merge):

   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```

   Em *Actions → CD - Azure App Service* o estágio 1 roda (build, Playwright, push) e o estágio 2 aparece
   como **pulado** (o resumo avisa "Deploy no Azure pulado"). As imagens `tevejo-backend:v1.0.0` e
   `tevejo-frontend:v1.0.0` já ficam no Docker Hub → **print do Docker Hub (aba Tags)**.

## Parte 2 – Aaron (conta do Azure)

Tudo pelo **Cloud Shell** (ícone `>_` no topo do https://portal.azure.com, modo **Bash**), sem instalar nada.

### 2.1 Criar o App Service

Troque `tevejo-SEUNOME` por um nome único (vira `https://tevejo-SEUNOME.azurewebsites.net`).

```bash
APP=tevejo-SEUNOME
RG=rg-tevejo
REGIAO=eastus      # Azure for Students só libera algumas regiões; se der erro de "policy", tente eastus2 ou centralus

az group create -n $RG -l $REGIAO
az appservice plan create -g $RG -n plan-tevejo --is-linux --sku B1

# Cria o app com uma imagem provisória; o pipeline troca para o compose do TeVejo no 1º deploy.
# (se a CLI reclamar do parâmetro, use --deployment-container-image-name nginx:alpine)
az webapp create -g $RG -p plan-tevejo -n $APP --container-image-name nginx:alpine

az webapp config set -g $RG -n $APP --always-on true
az webapp log config -g $RG -n $APP --docker-container-logging filesystem
```

Plano **B1** porque o gratuito (F1) não tem memória para 3 containers. Custa ~US$ 13/mês dos créditos do
Azure for Students — **apague tudo depois da avaliação**: `az group delete -n rg-tevejo`.

### 2.2 Dar acesso ao GitHub Actions

```bash
SUB=$(az account show --query id -o tsv)
az ad sp create-for-rbac --name gh-tevejo --role contributor \
  --scopes /subscriptions/$SUB/resourceGroups/rg-tevejo --json-auth
```

O comando imprime um JSON (`clientId`, `clientSecret`, ...). Ele é uma senha: não mande no grupo, cadastre direto no GitHub.
O acesso fica restrito ao grupo `rg-tevejo`.

### 2.3 Cadastrar no GitHub

*Settings → Secrets and variables → Actions* (Aaron, ou quem for admin do repositório):

| Onde | Nome | Valor |
|---|---|---|
| aba **Secrets** | `AZURE_CREDENTIALS` | o JSON inteiro do passo 2.2 |
| aba **Variables** | `AZURE_WEBAPP_NAME` | `tevejo-SEUNOME` |
| aba **Variables** | `AZURE_RESOURCE_GROUP` | `rg-tevejo` |

### 2.4 Implantar

*Actions → CD - Azure App Service → Run workflow* → tag `v1.0.0` → *Run*.
O estágio 2 configura o App Service, espera a versão nova responder (a 1ª subida leva uns 5–10 min) e roda o Playwright na URL pública.
Dali em diante, cada `git push` de uma tag nova já implanta sozinho.

## Evidências (prints)

| Pedido na atividade | O que printar |
|---|---|
| Registro de imagens | Docker Hub → `tevejo-backend` e `tevejo-frontend` → aba *Tags* com `v1.0.0` |
| App Service "Docker Compose" com YAML | Portal → App Service → *Centro de Implantação* (ou *Configuração → Configurações do contêiner*): tipo Docker Compose com a prévia do YAML |
| Pipeline de Release | GitHub → *Actions* → execução do *CD - Azure App Service* mostrando os 2 estágios verdes |
| Service Connection | GitHub → *Settings → Secrets and variables → Actions* (`DOCKERHUB_*`, `AZURE_CREDENTIALS`; os valores não aparecem) |
| Aplicação no ar | `https://tevejo-SEUNOME.azurewebsites.net` (e `/api/health/` mostrando `"versao": "v1.0.0"`) |
| Logs dos 3 serviços | Portal → App Service → *Monitoramento → Fluxo de log*: Postgres `ready to accept connections`, backend `Listening at: http://0.0.0.0:8000`, nginx `start worker processes` |

## Problemas comuns

| Sintoma | Causa / solução |
|---|---|
| `create-for-rbac` dá "Insufficient privileges" | A conta não pode criar *App registrations*. Tente com uma conta pessoal no Azure for Students, ou peça ao professor/TI |
| Estágio 2 não aparece / fica pulado | Falta a variável `AZURE_WEBAPP_NAME` (aba *Variables*, não *Secrets*) |
| `Login failed` no passo "Login no Azure" | `AZURE_CREDENTIALS` incompleto: cole o JSON inteiro, com as chaves `{ }` |
| Site em "Application Error" na 1ª subida | Download das 3 imagens + criação do banco demoram; o pipeline espera até 15 min. Veja o Fluxo de log |
| `400 Bad Request` na API | `DJANGO_ALLOWED_HOSTS` errado (o pipeline usa `AZURE_WEBAPP_NAME`; confira o nome) |
| Login com Google não funciona no Azure | Adicionar `https://<app>.azurewebsites.net` em *Authorized JavaScript origins* do client OAuth no Google Cloud |
| Postgres com erro de permissão | Não mapear o banco para `${WEBAPP_STORAGE_HOME}` (Azure Files não aceita as permissões do Postgres); manter o volume nomeado `db_data` |
