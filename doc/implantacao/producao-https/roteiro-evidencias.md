# Roteiro das evidências (PDF da Tarefa 4)

## Opção A: sem Docker na máquina (pelo GitHub Actions)

Abra **Actions → HTTPS local → a execução mais recente (verde)** e tire os prints destes passos, abrindo cada um:

| Print exigido | Passo do workflow |
|---|---|
| Containers em execução | `Evidência: containers em execução` |
| Gunicorn em execução | `Evidência: Gunicorn em execução (servidor de produção do backend)` |
| NGINX em funcionamento | `Evidência: NGINX em funcionamento (proxy reverso + HTTPS)` (mostra o 301 de HTTP para HTTPS, a resposta HTTPS com `Server: nginx` e o certificado) |
| Aplicação via HTTPS | Artefato `evidencias-tarefa4` (arquivo `app-https.png`), no fim da página da execução. Junte o print do passo `Teste ponta a ponta`, que mostra a URL `https://localhost` e os testes passando |
| Pipeline de CI | A página da execução com todos os passos verdes |

O print do navegador com o cadeado só sai numa máquina com Docker (Opção B, passo 2).

## Opção B: na máquina, com Docker

Comandos para tirar cada print exigido. Rode na raiz do repositório, com o Docker Desktop aberto.

## 0. Subir a stack

```powershell
copy .env.example .env      # se ainda não tiver; troque DJANGO_SECRET_KEY e POSTGRES_PASSWORD
docker compose up -d --build --wait
```

## 1. Containers em execução

```powershell
docker compose ps
```

O print deve mostrar `db`, `backend` e `frontend` com status `Up (healthy)`. Só o frontend tem portas `80` e `443` publicadas.

## 2. Aplicação funcionando via HTTPS

Abra `https://localhost` no navegador. O aviso de certificado autoassinado é esperado: clique em "Avançado" e depois em "Continuar". Tire o print com a barra de endereço mostrando `https://` e uma tela que carregue dados da API, por exemplo "Conteúdos educacionais".

Opcional: clique no ícone do cadeado ou do aviso e mostre o certificado emitido para `localhost`, organização `TeVejo`.

## 3. NGINX em funcionamento

```powershell
docker compose exec frontend nginx -t
curl.exe -skI http://localhost/api/health/
curl.exe -skI https://localhost/api/health/
```

- `nginx -t`: o resultado esperado é "syntax is ok" e "test is successful".
- O primeiro curl mostra `301` com `Location: https://...`, ou seja, o NGINX redirecionando HTTP para HTTPS.
- O segundo mostra `200`, `Server: nginx` e `Strict-Transport-Security`.
- Mais um print: `docker compose logs frontend | Select-String https` mostra a linha "[https] Certificado ...".

## 4. Gunicorn em execução

```powershell
docker compose top backend
docker compose logs backend | Select-String -Pattern "Booting worker|Listening at"
```

O `top` mostra um processo `gunicorn` master (root) e 3 workers (usuário `app`). Os logs mostram `Listening at: http://0.0.0.0:8000` e um "Booting worker" para cada worker.

## 5. Pipeline de CI

No GitHub, vá em **Actions → HTTPS local** e tire o print da execução verde da branch do backend, com os passos *Build das imagens*, *Validar NGINX e o certificado* e *Teste ponta a ponta*. Pode incluir também os workflows *CI/CD Backend* e *CI/CD Frontend*, que constroem e publicam as imagens no Docker Hub.

## 6. Testes ponta a ponta locais (opcional)

```powershell
cd testes/e2e
npm ci
npx playwright install chromium
npm test
```

## 7. Descrição dos trios

Copie a tabela "Divisão de responsabilidades" de `relatorio-tarefa4.md`.
