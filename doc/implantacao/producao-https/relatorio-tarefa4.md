# Tarefa 4: Preparando para a produção (TeVejo)

**Repositório:** https://github.com/tads-cnat/tevejo, branches `chore/front-prod` (frontend) e `423-preparando-para-a-produção---backend---dsc---tarefa-4` (backend)

## Arquitetura

```text
Cliente ──HTTPS (443)──► NGINX (container frontend) ──HTTP, rede interna──► Gunicorn + Django (container backend) ──► PostgreSQL (container db)
           80 → 301 → 443    serve o Angular e faz proxy de /api, /admin, /static, /media    3 workers sem root                   rede isolada, sem internet
```

Tudo sobe com `docker compose up --build`. Só o NGINX publica portas no host (80 e 443). O backend e o banco ficam em redes internas do Docker. O banco fica numa rede `internal`, sem saída para a internet.

## Decisões arquiteturais

- **O NGINX termina o TLS.** O certificado e a configuração de HTTPS ficam num lugar só. O Gunicorn recebe HTTP simples na rede interna, onde ninguém de fora chega. O NGINX avisa o Django que a conexão original era HTTPS pelo header `X-Forwarded-Proto` e manda o IP real do cliente em `X-Real-IP`.
- **NGINX no mesmo container do frontend.** A imagem é multi-stage: o Node gera o bundle do Angular e o NGINX serve esses arquivos estáticos e faz o proxy reverso. Assim fica um container a menos e o mesmo servidor entrega o site e a API, sem problema de CORS.
- **Certificado autoassinado gerado pelo OpenSSL.** Se não houver certificado em `certs/`, o container gera um na subida (RSA 2048, SAN `localhost`/`127.0.0.1`, validade de 365 dias). Com um domínio real, basta montar o certificado de uma CA, como o Let's Encrypt; a rota ACME já está liberada. A chave privada não vai para o Git nem para a imagem.
- **HTTPS ligado por variável (`ENABLE_HTTPS`).** Fica `true` no compose local. No Azure fica `false`, porque o ingresso do Azure já termina o TLS e o NGINX recebe HTTP, mas continua repassando `X-Forwarded-Proto: https`. É a mesma imagem nos dois ambientes.
- **Segurança no HTTPS.** Só TLS 1.2 e 1.3. O HSTS é enviado apenas quando a conexão é HTTPS. Os cookies do Django saem `Secure` e `SameSite=Lax`, o CSRF aceita a origem `https://localhost`, e o Django redireciona HTTP para HTTPS (exceto o healthcheck interno).
- **Gunicorn como servidor de produção.** A configuração fica em `gunicorn.conf.py` em vez de ir na linha de comando. Os workers são ajustáveis por variável de ambiente, os processos rodam sem root, há timeout e limites de cabeçalho, cada worker é reciclado depois de 1000 requisições, e o log de acesso mostra o IP real do cliente.
- **CI.** O workflow `https.yml` constrói as duas imagens, sobe a stack completa, valida o NGINX (`nginx -t`) e o certificado (curl com `--cacert`, sem ignorar erros de TLS) e roda os testes ponta a ponta com Playwright em `https://localhost`. Ele dispara em push na `main` e em PRs que alterem a infraestrutura.

## Divisão de responsabilidades

A equipe tem seis pessoas, então a divisão foi feita em dois trios em vez de duplas, com a mesma separação sugerida no enunciado (frontend e backend).

| Trio | Integrantes | Responsabilidades |
|---|---|---|
| Frontend | Manoel, João e Yuri | Dockerfile multi-stage do frontend; NGINX como proxy reverso (separado em snippets); HTTPS com certificado OpenSSL gerado na subida; modos HTTP/HTTPS; arquivos estáticos com cache |
| Backend | Lorrany, Aaron e Ramon | Dockerfile do backend e Gunicorn (`gunicorn.conf.py`); ajustes do Django atrás do proxy (cookies Secure, CSRF, `X-Forwarded-Proto`, IP real); integração do TLS ao Docker Compose; testes ponta a ponta sob HTTPS com Playwright; CI que valida as imagens e gera as evidências |

## Testes ponta a ponta sob HTTPS (Playwright)

- Saúde: navegador → NGINX → Django → Postgres, e o Angular buscando dados reais da API.
- HTTP → HTTPS com 301, preservando o caminho e a query, e envio de HSTS.
- O Django reconhece o HTTPS vindo do proxy, sem laço de redirecionamento.
- O cookie `csrftoken` sai com `Secure` e `SameSite=Lax`.
- O CSRF aceita o formulário vindo de `https://localhost` e recusa o que vem sem token (403).
- O Gunicorn (porta 8000) não é acessível fora do Docker.
