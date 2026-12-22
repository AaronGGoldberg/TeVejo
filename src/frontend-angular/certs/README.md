# HTTPS no TeVejo

O Compose habilita TLS no NGINX por padrão. A porta 443 serve a aplicação. A porta 80 redireciona com 301 e preserva o caminho e a consulta. As exceções são o healthcheck do NGINX e a validação ACME. O Django recebe o protocolo pelo proxy e ativa cookies seguros e redirecionamento quando ENABLE_HTTPS ou DJANGO_FORCE_HTTPS está ativo.

## Configuração local

Para um arquivo `.env` anterior, ajuste as variáveis abaixo. Preserve as demais configurações. As portas ficam em 127.0.0.1 por padrão.

```dotenv
ENABLE_HTTPS=true
SSL_DOMAIN=localhost
SSL_DAYS=365
DJANGO_CSRF_TRUSTED_ORIGINS=https://localhost,https://127.0.0.1
```

O Compose monta esta pasta em `/etc/nginx/certs`. Sem os dois arquivos, o NGINX gera um certificado RSA de 2048 bits com SAN para localhost, 127.0.0.1 e o domínio informado. Ele reutiliza o par nas próximas inicializações. Um par incompleto interrompe a inicialização para preservar o arquivo existente.

Para gerar manualmente antes da primeira subida, execute `sh src/frontend-angular/certs/gerar-certificado.sh localhost 365` na raiz. Esse script sobrescreve o par existente. Faça backup antes de renovar. Nunca publique a chave privada.

## Verificação na raiz do projeto

```bash
docker compose up -d --build --wait
docker compose exec -T frontend nginx -t
cert=src/frontend-angular/certs/server.crt
openssl x509 -in "$cert" -noout -dates -ext subjectAltName
curl -I 'http://localhost/api/health/?teste=tls'
curl --cacert "$cert" -i https://localhost/api/health/
cd testes/e2e
npm ci
npx playwright install chromium
npm test
```

Confira o destino do 301, a resposta 200 da API com banco disponível e o cabeçalho Strict-Transport-Security. O workflow **HTTPS local** registra a validação do certificado e disponibiliza o relatório **playwright-https** após a execução dos testes. A exceção do Playwright para certificados autoassinados vale apenas para as origens locais HTTPS na porta padrão.

## Outros ambientes

- Para HTTP local, defina `ENABLE_HTTPS=false`, `DJANGO_FORCE_HTTPS=False`, origens CSRF com http e execute os testes com `BASE_URL=http://localhost npm test`. Recrie os serviços após alterar o ambiente.
- Com TLS no ingresso do Azure, mantenha `ENABLE_HTTPS=false` no frontend e `DJANGO_FORCE_HTTPS=True` no backend. O ingresso deve encaminhar o protocolo original e restringir o acesso direto. Use a origem pública HTTPS para CSRF.
- Para TLS público no NGINX, forneça a cadeia completa em `server.crt` e a chave em `server.key`. Atualize os hosts permitidos e as origens CSRF. Reinicie o frontend após renovar o certificado. O certificado local não é adequado para produção.
