# Relatório de blindagem de segurança do TeVejo

| | |
| :-- | :-- |
| **Data** | 26/11/2026 |
| **Responsável** | Ramon Couto |
| **Branch** | `seguranca-blindagem` |
| **Motivo** | O TeVejo vai ser hospedado primeiro no Azure (Container Apps) e depois em um servidor próprio, que também roda outras aplicações. Era preciso reduzir a superfície de ataque antes de qualquer exposição à internet. |
| **Escopo** | Backend (Django), frontend (Angular), proxy (nginx), containers (Docker) e pipeline de deploy. |
| **Fora do escopo agora** | Domínio, HTTPS e Cloudflare Tunnel (decisão adiada até o grupo definir o domínio). Tudo foi deixado configurável por variável de ambiente, sem nenhum domínio escrito no código. |

> Este documento existe para ser **auditado**. Cada controle diz onde está no código e **como foi verificado**.
> A verificação "na stack" significa: imagens Docker construídas, stack completa no ar (Postgres + Django + nginx) e requisições reais, a partir de `curl` e de um navegador.
> O que **não** pôde ser verificado está dito de forma explícita na seção 8.

## 1. Resumo

- **Força bruta:** limite de tentativas por IP (nginx e Django), bloqueio temporário da conta após várias senhas erradas e bloqueio do login do admin (django-axes).
- **Injeção de SQL:** a auditoria do código não achou SQL cru (o ORM do Django parametriza as consultas). Foram acrescentados limites de tamanho de pedido.
- **Headers HTTP:** CSP, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP e HSTS (este só quando a conexão chega por HTTPS). A versão do nginx não é revelada.
- **Diretórios e arquivos:** listagem de pasta desligada, `.git`, `.env`, backups, código-fonte e arquivos de configuração bloqueados, e varreduras comuns de bots cortadas.
- **Admin:** saiu do endereço óbvio `/admin/` para um endereço secreto definido por variável, com o visual do TeVejo, `noindex` e páginas 404/403 próprias.
- **Sessão (JWT):** o refresh token passou a ser trocado a cada renovação e invalidado no logout.
- **Segredos:** o sistema se recusa a subir em produção com chave secreta ausente, fraca ou de exemplo.
- **Containers:** os processos que atendem as requisições rodam sem privilégios, o banco fica numa rede isolada sem internet, há limites de memória e de processos, e a porta só é publicada em `127.0.0.1` por padrão.

## 2. Ameaças e controles

"Na stack" = verificado com a stack Docker no ar (ver o parágrafo no topo).

| # | Ameaça | Controle | Onde está | Como foi verificado |
| :-: | :-- | :-- | :-- | :-- |
| 1 | Força bruta no login | Limite por IP: **60 tentativas/min** (rajada de 20) no nginx, em login, cadastro e renovação de token, e **60/min** no login do Django. Errar a senha algumas vezes é normal e não é barrado | `config/throttles.py`, `usuarios/views.py`, `nginx.conf` (`limit_req_zone … login`) | Testes `LimiteDeLoginPorIPTests` e `LimiteDeCadastroTests`. **Na stack:** 14 logins errados seguidos, e a 7ª tentativa em diante recebeu `429` |
| 2 | Adivinhar a senha de uma conta (mesmo trocando de IP) | Após **15 senhas erradas** o e-mail/usuário fica bloqueado por **10 min**, em qualquer IP. O contador fica no cache em banco, compartilhado entre os workers | `usuarios/bloqueio.py`, `LoginView` | `BloqueioDeContaTests` (4 testes). **Na stack:** 8 erradas retornaram `400`, a 9ª e a 10ª `429`, e o login com a senha **certa** também deu `429` |
| 3 | Força bruta no admin | `django-axes`: bloqueio por usuário + IP após 5 falhas, por 30 min | `config/settings.py` (`AXES_*`) | Configuração revisada. **Sem teste**: o axes fica desligado na suíte (`AXES_ENABLED = not TESTANDO`) |
| 4 | Injeção de SQL | Auditoria: nenhum `.raw()`, `.extra()`, `RawSQL` ou SQL concatenado. O único `cursor.execute` é `SELECT 1` fixo (healthcheck) | Busca em `backend_django` | `grep` no código (seção 9) |
| 5 | XSS por texto de usuário | O pipe `textoRico` escapa todo HTML digitado antes de formatar; links só aceitam `http(s)` ou caminho interno | `src/app/shared/texto-rico/texto-rico.ts` | Revisão do código. Já havia testes de unidade antes desta blindagem |
| 6 | XSS / clickjacking / sniffing | Cabeçalhos de segurança e **CSP** sem `unsafe-inline` nem `unsafe-eval` em scripts do app | `nginx-snippets/seguranca.conf`, `nginx.conf` | **Na stack:** headers presentes na home. Navegador: home e login carregam com o CSP ligado e o botão do Google aparece (ver o achado A) |
| 7 | Vazamento de versão e de rotas | `server_tokens off`; Swagger/schema **só em desenvolvimento**; tela navegável da API só em desenvolvimento | `nginx.conf`, `config/urls.py`, `config/settings.py` | **Na stack:** `Server: nginx` sem versão; `/api/docs/` e `/api/schema/` retornam `404`. Testes `ConfiguracaoDeProducaoTests` |
| 8 | Listagem de diretório | `autoindex off` e `try_files $uri /index.html` (sem `$uri/`) | `nginx.conf` | **Na stack:** `/assets/home/` não mostra "Index of" |
| 9 | Arquivos sensíveis expostos (`.git`, `.env`, `.sql`, `.bak`, `.py`…) | `404` para arquivos ocultos e por extensão | `nginx.conf` | **Na stack:** `/.env`, `/.git/config` e `/backup.sql` retornam `404` |
| 10 | Scanners e bots | `444` (fecha a conexão) para User-Agents de ferramentas de ataque e para caminhos de sistemas que não usamos (`wp-admin`, `phpmyadmin`, `.php`…) | `nginx.conf` | **Na stack:** `/wp-login.php` e o User-Agent `sqlmap` fecharam a conexão sem resposta. `TRACE` retornou `405` |
| 11 | Admin num endereço previsível | Endereço vem de `DJANGO_ADMIN_URL` (mesma variável no backend e no nginx); `/admin/` deixa de chegar ao Django | `config/urls.py`, `nginx.conf` | **Na stack** (com `painel-x1`): o login do admin abre no endereço secreto, com o CSS do TeVejo e `noindex`. `/admin/` devolve o app Angular (página 404 do site), nunca o Django |
| 12 | Roubo e reuso de refresh token | `ROTATE_REFRESH_TOKENS` e `BLACKLIST_AFTER_ROTATION`; rota `POST /api/usuarios/logout/` | `config/settings.py` (`SIMPLE_JWT`), `usuarios/views.py` | `RefreshTokenTests`. **Na stack:** o refresh novo difere do antigo; reusar o antigo deu `401`; o logout deu `204` e o refresh depois do logout deu `401` |
| 13 | Token antigo que nunca expira | `TokenAuthentication` removida. Nenhuma rota emitia esse token | `config/settings.py` | Busca no código: nenhum uso de `Token.objects` |
| 14 | Subir em produção com chave fraca | Recusa chave ausente, curta (<32), de exemplo ou `django-insecure`; recusa `ALLOWED_HOSTS` com `*` | `config/settings.py` | `ConfiguracaoDeProducaoTests` (3 testes). **Na stack:** o container sobe com chave forte; o compose recusa subir sem `DJANGO_SECRET_KEY` |
| 15 | Cookies e transporte | `HttpOnly`, `SameSite=Lax`, e `Secure` + redirecionamento HTTPS quando `DJANGO_FORCE_HTTPS=True`; HSTS enviado pelo nginx só sobre HTTPS | `config/settings.py`, `nginx.conf` (`$hsts`) | Revisão. O HSTS só pode ser testado com HTTPS real (seção 8) |
| 16 | Corpo gigante / conexão lenta | `client_max_body_size 10M`, timeouts, limite de linha e de campos no gunicorn, limites de upload no Django | `nginx.conf`, `Dockerfile` do backend, `settings.py` | O container sobe com os parâmetros do gunicorn. Os limites em si não foram exercitados |
| 17 | Upload malicioso | O `ImageField` valida o conteúdo real com Pillow. Mídias saem com `CSP: sandbox` e `nosniff` | `serializers`, `nginx.conf` (`location /media/`) | **Na stack:** `/media/…` devolve `CSP: default-src 'none'; img-src 'self'; sandbox` e `nosniff`. A validação de upload já existia e não foi alterada |
| 18 | Comprometimento de um container | Workers do gunicorn rodam como usuário `app` (sem root); `no-new-privileges`; limites de memória e de processos | `Dockerfile`, `docker-compose.yml` | **Na stack:** `docker top` mostra o master como root e os workers com outro usuário (não root) |
| 19 | Banco acessível por outras aplicações ou pela internet | Banco numa rede **interna** (`internal: true`), sem porta publicada e sem rota para a internet | `docker-compose.yml` | **Na stack:** de dentro do container do banco, `example.com` não é alcançado e `docker port` não lista nenhuma porta |
| 20 | Segredos fracos no compose | `DJANGO_SECRET_KEY` e `POSTGRES_PASSWORD` **obrigatórios** | `docker-compose.yml` | `docker compose config` sem as variáveis falha com mensagem clara |
| 21 | Site exposto sem querer | Porta 80 publicada só em `127.0.0.1` (`BIND_ADDR`) | `docker-compose.yml` | `docker compose config` e acesso por `127.0.0.1` |
| 22 | Erros que revelam detalhes técnicos | Páginas 400/403/404/500 do Django e 403/404/429/5xx do nginx próprias; rotas inexistentes do Angular mostram uma 404 do site | `backend_django/templates/`, `frontend-angular/public/erros/`, `pages/nao-encontrado/` | `PaginasDeErroTests`. **Na stack:** `/.env` devolve a página "Não encontramos esta página" do TeVejo, e `/media/x.png` (Django) também |
| 23 | Todos os usuários parecerem um só IP atrás de proxy | O nginx lê o IP real (`REAL_IP_HEADER`) só quando o pedido vem de proxy privado e o repassa ao Django em `X-Real-IP`; o Django usa esse IP nos limites e no axes | `nginx.conf`, `config/throttles.py` (`ip_do_cliente`) | Revisão e testes de unidade dos limites. **Não validado no Azure** (seção 8) |

## 3. Admin (visual e endereço)

- O Django Admin existente foi mantido: ele já gerencia curadores, conviventes e demais cadastros.
- Endereço: variável `DJANGO_ADMIN_URL`, a **mesma** no backend e no nginx (no Azure, uma única configuração de aplicativo vale para os dois containers).
- Visual do TeVejo: paleta, fonte Fredoka/Radio Canada, logo, cabeçalho claro com a faixa de cores do site e modo escuro. Arquivos: `backend_django/templates/admin/base_site.html` e `principal/static/admin/css/tevejo-admin.css`.
- `noindex, nofollow` nas páginas do admin. O `robots.txt` **não** cita o endereço, para não revelá-lo.

## 4. Auditoria de código e de dependências

| Verificação | Resultado |
| :-- | :-- |
| SQL cru no backend (`.raw(`, `.extra(`, `RawSQL`, `cursor`) | Nenhum, fora o `SELECT 1` fixo do healthcheck |
| Funções perigosas (`eval`, `exec`, `pickle`, `yaml.load`, `subprocess`, `os.system`, `mark_safe`) | Nenhuma no código do projeto |
| `innerHTML` no front | 8 usos, todos com o pipe `textoRico`, que escapa o HTML |
| `pip-audit` (dependências do backend) | **Nenhuma vulnerabilidade conhecida** |
| `npm audit --omit=dev` (dependências do front) | **6 vulnerabilidades** em `@angular/*` 21.2.12 (2 moderadas e 4 altas, entre elas negação de serviço em formatação de data e número e problemas no `HttpTransferCache`). Versões corrigidas existem (21.2.26). **Pendente**, ver seção 8 |

## 5. Achados durante a validação na stack

A validação com o Docker encontrou problemas que a revisão de código não pegou. Todos foram corrigidos:

| | Achado | Correção |
| :-: | :-- | :-- |
| A | **O CSP deixava o site sem estilo.** O build de produção do Angular carrega o CSS com um `onload` inline, e o CSP o bloqueava. Só aparece em produção. | `angular.json`: `inlineCritical: false` no build de produção. Depois da correção, o DOM não tem nenhum atributo `on…` e a home e o login carregam estilizados |
| B | **O limite "por IP" atrás de proxy puniria todos juntos.** No Azure, no túnel ou em CDN, o nginx só vê o IP do proxy. | Leitura do IP real (`REAL_IP_HEADER`, padrão `X-Forwarded-For`, que é o que o ingresso do Container Apps envia) e uso de `X-Real-IP` no Django |
| C | **Limite por IP apertado demais para redes compartilhadas** (ex.: laboratório da faculdade). 6/min bloquearia gente legítima. | Subiu para 20/min no nginx e 30/min no Django, e depois para 60/min nos dois, mais o bloqueio de conta em 15 erros (antes 8), porque o limite anterior ainda era apertado para o uso normal. A proteção contra adivinhar senha de uma conta continua no bloqueio por conta |
| D | **Com HTTPS forçado, o healthcheck do container receberia um redirecionamento** e falharia. | `SECURE_REDIRECT_EXEMPT` para `/api/health/` |
| E | **O endereço do admin usava duas variáveis diferentes** (backend e nginx), o que no Azure poderia dessincronizar. | Passou a ser a mesma variável, `DJANGO_ADMIN_URL`, nos dois |
| F | **No Azure, a API ficou sem acesso ao banco na v1.2.0** (`/api/health/` com `503`, `banco: indisponivel`). Os workers do gunicorn passaram a rodar como o usuário `app` (item 18), mas herdam `HOME=/root`. Com o banco exigindo SSL (`PGSSLMODE=require`, Azure Database for PostgreSQL), o driver procura o certificado de cliente em `$HOME/.postgresql/` e falha com `could not open certificate file "/root/.postgresql/postgresql.crt": Permission denied`. A subida (`migrate`, que roda como root) passava, e só as requisições falhavam. **A validação local não pegou** porque o Postgres local não usa SSL. | `ENV HOME=/app` no `Dockerfile` do backend. **Causa comprovada por reprodução:** Postgres com SSL ligado, mesma imagem. Sem a correção, `503` e o erro acima; com a correção, `200` e `banco: ok`, **com os workers ainda sem root** |
| G | **No Azure, trocar a foto de perfil dava erro 500.** O Django grava o arquivo e depois muda a permissão dele (`FILE_UPLOAD_PERMISSIONS = 0o644`). No Azure Files todo arquivo pertence ao `root` e os workers rodam como `app`, então o `chmod` falha com `PermissionError: [Errno 1] Operation not permitted`, **depois** de o arquivo já ter sido gravado. O volume não tem opções de montagem (`mountOptions`). | `FILE_UPLOAD_PERMISSIONS = None` (não mexe na permissão) e o usuário `app` com uid/gid fixos em 1000. **Causa comprovada por reprodução** com um volume CIFS (mesmo tipo do Azure Files, arquivos `root:root` 0777): sem a correção `HTTP 500` e o erro acima; com a correção `HTTP 200`, e a foto é servida de volta. Testes: `UploadEmVolumeDeRedeTests` (falham com a configuração antiga). **Não verificado:** se a montagem real do Azure é gravável por usuário sem root; se a gravação for negada, definir nas opções do volume `uid=1000,gid=1000,dir_mode=0777,file_mode=0666` |

## 6. Como implantar com segurança

### Azure Container Apps (primeira etapa)

O pipeline (`cd-azure.yml`) **só troca a imagem** dos Container Apps `tevejo-backend` e `tevejo-frontend` (grupo `rg-tevejo`). Ele **não** lê os segredos do GitHub e **não** altera as variáveis de ambiente: valem as que já estão configuradas em cada Container App. Confira, em cada um, em *Variáveis de ambiente* (ou com `az containerapp show -n tevejo-backend -g rg-tevejo --query "properties.template.containers[0].env"`):

| Container App | Variável | O que conferir |
| :-- | :-- | :-- |
| `tevejo-backend` | `DJANGO_SECRET_KEY` | **32+ caracteres** e que não seja de exemplo (senão o backend recusa subir) |
| `tevejo-backend` | `DJANGO_ALLOWED_HOSTS` | Lista de domínios, **sem `*`** (senão o backend recusa subir) |
| `tevejo-backend` | `DJANGO_ADMIN_URL` | **Nova.** Endereço secreto do admin (sem barras). Sem ela o admin fica em `/admin/` |
| `tevejo-frontend` | `DJANGO_ADMIN_URL` | **O mesmo valor do backend** (o nginx usa para liberar o caminho) |
| `tevejo-backend` | `DJANGO_FORCE_HTTPS` | `True` (o ingresso do Container Apps entrega HTTPS) |

Se o backend novo não subir, a revisão antiga deve continuar no ar (modo de revisão única) e o pipeline falha na checagem de saúde, sem derrubar o site. Isso é o esperado do Container Apps, mas **não foi verificado** aqui.

O arquivo `infra/azure/docker-compose.azure.yml` é do pipeline antigo (App Service) e **não é usado** pelo pipeline atual.

### Servidor próprio (depois)

1. Copie `.env.example` para `.env` e preencha **obrigatoriamente** `DJANGO_SECRET_KEY` e `POSTGRES_PASSWORD`; defina `DJANGO_ADMIN_URL`.
2. Deixe `DJANGO_DEBUG=False`, `DJANGO_EXPOSE_DOCS=False` e `LOGIN_RATE=60`.
3. Com HTTPS (domínio ou túnel): `DJANGO_FORCE_HTTPS=True`. Com túnel/CDN na frente, ajuste `REAL_IP_HEADER` (ex.: `CF-Connecting-IP` no Cloudflare).
4. `docker compose up -d --build`. O site responde em `127.0.0.1`; a exposição à internet fica por conta do túnel/proxy.
5. Crie o administrador: `docker compose exec backend python manage.py createsuperuser`, com senha longa.

## 7. Testes automatizados

| Arquivo | O que cobre |
| :-- | :-- |
| `backend_django/usuarios/test_seguranca.py` | Limite de login e de cadastro por IP, bloqueio de conta (4 casos), rotação e invalidação do refresh token, validação de configuração de produção, páginas de erro 404/403/CSRF |
| `frontend-angular/src/app/core/auth.interceptor.spec.ts` | Ao perder a sessão, o front invalida o refresh no servidor |
| `frontend-angular/src/app/pages/nao-encontrado/nao-encontrado.spec.ts` | Página 404 do app |

Resultado: suíte do backend com **192 testes passando** e front com **53 testes passando** (14 arquivos). A validação na stack (seção 2) foi feita à mão e **não** está automatizada.

## 8. O que NÃO foi feito ou não foi verificado

Para a auditoria, estes pontos precisam estar claros:

1. **Não foi testado no Azure de verdade.** A stack foi validada localmente com `docker-compose.yml`. No Container Apps, dois pontos são **suposições**: (a) o ingresso entrega o IP de quem acessa em `X-Forwarded-For` (o padrão), e o limite de login passa a ser por pessoa; confira no primeiro deploy, verificando se um usuário bloqueado não bloqueia os demais; (b) o `DJANGO_FORCE_HTTPS=True` com o HSTS. Também **não foi verificado** que o volume de mídias aceita escrita pelo usuário sem privilégios (o `chown` agora é tolerante a falha, mas o upload de foto deve ser testado após o deploy).
2. **O HSTS e os cookies `Secure` não foram testados**, porque dependem de HTTPS real.
3. **O CSP foi testado só em parte:** home, login, tela de mapa (tiles do OpenStreetMap) e o botão do Google. Não foram percorridas todas as telas. O VLibras roda num iframe isolado com regra própria; só foi confirmado que a regra é entregue, **não** que o tradutor funciona. Se algo quebrar, o console do navegador mostra o bloqueio.
4. **`django-axes` sem teste automatizado** (desligado na suíte e não exercitado na stack). Teste à mão: errar a senha do admin 5 vezes e ver o bloqueio.
5. **Vulnerabilidades do Angular** (seção 4) **não foram corrigidas.** A atualização foi tentada e **revertida de propósito**, por conflitos de dependência entre os pacotes `@angular/*`. Recomenda-se uma branch própria, atualizando todos os pacotes juntos (`@angular/*` em 21.2.26 e `@angular/build` e `@angular/cli` em 21.2.31), com build e testes. O `package.json` e o `package-lock.json` estão **idênticos aos de antes**.
6. **Tokens no `localStorage`.** O JWT fica no `localStorage`, o que depende de o site não ter XSS (por isso o CSP e o escape de HTML). Mover para cookie `HttpOnly` exigiria reescrever a autenticação e não foi feito.
7. **Sem verificação em duas etapas (2FA)** no admin. Foi uma decisão. Recomendado para quando o site estiver na internet.
8. **Regra de hierarquia do CDU-014** (Gerenciar Administradores, Fluxo Alternativo I) segue pendente.
9. **`/admin/` e pastas inexistentes respondem `200`** com o app Angular (que mostra a página 404 do site), porque o app é uma SPA. Não chega ao Django, mas o código HTTP não é `404`.
10. **O header de IP é aceito de qualquer proxy com IP privado.** Quem acessa a porta local por `127.0.0.1` poderia forjar o próprio IP para fugir do limite. Isso só vale para acesso local, pois o site fica em `127.0.0.1` ou atrás do Azure/túnel.
11. **Mapa de serviços:** o Overpass (serviço público de terceiros) respondeu `502` na validação, o que não tem relação com o CSP. A tela mostra o aviso e tenta servidores reserva.
12. **Sem backup, monitoramento ou fail2ban no servidor.** Os logs de segurança do Django saem no console do container. Backup dos volumes `db_data` e `media` é de quem hospeda.
13. **Limites do Django usam cache em banco** (um acesso ao banco por tentativa de login). É aceitável para este porte; para muito tráfego, use Redis.
14. **Limites de recurso (memória, processos) e `no-new-privileges`** foram aplicados e a stack subiu com eles, mas não houve teste de carga.

## 9. Como reproduzir as verificações

**Testes automatizados**

```powershell
cd src\backend_django
.\venv\Scripts\python.exe manage.py test usuarios.test_seguranca
.\venv\Scripts\python.exe manage.py test
cd ..\frontend-angular
npm test -- --watch=false
```

**Auditoria de dependências e de código**

```powershell
cd src\backend_django
.\venv\Scripts\python.exe -m pip_audit -r requirements.txt
rg -n "\.raw\(|\.extra\(|RawSQL|cursor\(" . --glob "!venv" --glob "!**/migrations/**"
cd ..\frontend-angular
npm audit --omit=dev
```

**Sintaxe do nginx com a imagem oficial**

```powershell
docker run --rm -e BACKEND_HOST=backend:8000 -e BACKEND_SCHEME=http -e BACKEND_SERVER_NAME=backend -e NGINX_ENTRYPOINT_LOCAL_RESOLVERS=1 -e DJANGO_ADMIN_URL=painel-x1 -e LOGIN_RATE=60 -e REAL_IP_HEADER=X-Forwarded-For -v ${PWD}/src/frontend-angular/nginx.conf:/etc/nginx/templates/default.conf.template:ro -v ${PWD}/src/frontend-angular/nginx-snippets:/etc/nginx/snippets:ro nginx:1.27-alpine nginx -t
```

**Stack completa** (com `DJANGO_SECRET_KEY` e `POSTGRES_PASSWORD` no `.env`)

```powershell
docker compose up -d --build --wait
curl.exe -I http://127.0.0.1/                                          # headers de segurança; Server sem versão
curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1/.env             # 404
curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1/.git/config      # 404
curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1/api/docs/        # 404 (Swagger desligado)
curl.exe -s -o NUL -w "%{http_code}" -A "sqlmap/1.7" http://127.0.0.1/ # 000 (conexão fechada)
docker compose down -v                                                  # remove também os volumes
```

Para o limite de login, envie mais de 80 tentativas por minuto para `/api/usuarios/login/` (esperado: `429`). Para o bloqueio de conta, erre a senha da mesma conta 15 vezes e tente a certa (esperado: `429`).

## 10. Histórico de mudanças (branch `seguranca-blindagem`)

| Conteúdo |
| :-- |
| Chave forte, limite de login, bloqueio por conta, JWT com rotação e admin em endereço secreto |
| Admin com o visual do TeVejo e páginas de erro 404, 403 e 500 |
| nginx blindado, páginas de erro e 404 no Angular |
| Containers sem privilégios, banco isolado, segredos obrigatórios e limites de login por variável |
| IP real atrás do proxy, limites realistas e CSP sem quebrar o CSS de produção (achados da seção 5) |
| `.claude` fora do repositório e `.gitignore` atualizado |
| `cdu.md` com os CDU-009, 029 e 030 implementados |
