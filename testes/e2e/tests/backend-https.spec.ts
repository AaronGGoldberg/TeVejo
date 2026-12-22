import { expect, test } from '@playwright/test';

/**
 * Backend (Django + Gunicorn) atrás do proxy reverso com HTTPS.
 *
 * Caminho testado: cliente --HTTPS--> nginx --HTTP (rede interna)--> Gunicorn --> Django.
 * O nginx termina o TLS e avisa o Django por X-Forwarded-Proto que o pedido original
 * era HTTPS. Estes testes conferem que o Django entende isso:
 *   - cookies saem com a flag Secure (só trafegam cifrados);
 *   - a proteção CSRF aceita o formulário enviado pela origem HTTPS;
 *   - o Gunicorn não fica exposto direto para quem está fora do Docker.
 *
 * Só rodam no HTTPS local do docker compose (https://localhost), onde temos
 * certeza da configuração (ENABLE_HTTPS=true).
 */

const ORIGENS_LOCAIS = ['https://localhost', 'https://127.0.0.1'];
const ADMIN = process.env.DJANGO_ADMIN_URL ?? 'admin';

test.describe('Backend atrás do proxy reverso (HTTPS)', () => {
  test.beforeEach(({ baseURL }) => {
    test.skip(!ORIGENS_LOCAIS.includes(new URL(baseURL!).origin), 'só no HTTPS local do docker compose');
  });

  test('o Django recebe o pedido como HTTPS e responde sem redirecionar de novo', async ({ request }) => {
    // Se o Django não reconhecesse o X-Forwarded-Proto, o SECURE_SSL_REDIRECT
    // mandaria um 301 para https mesmo o pedido já sendo HTTPS (laço de redirecionamento).
    const resposta = await request.get(`/${ADMIN}/login/`, { maxRedirects: 0 });
    expect(resposta.status()).toBe(200);
  });

  test('o cookie do CSRF sai com as flags Secure e SameSite', async ({ request }) => {
    const resposta = await request.get(`/${ADMIN}/login/`);
    expect(resposta.status()).toBe(200);

    const cookies = resposta.headersArray().filter((h) => h.name.toLowerCase() === 'set-cookie');
    const csrf = cookies.find((h) => h.value.startsWith('csrftoken='));
    expect(csrf, 'o Django deveria mandar o cookie csrftoken').toBeDefined();
    expect(csrf!.value).toMatch(/;\s*Secure/i);
    expect(csrf!.value).toMatch(/;\s*SameSite=Lax/i);
  });

  test('a proteção CSRF aceita o formulário vindo da origem HTTPS e barra o sem token', async ({
    request,
    baseURL,
  }) => {
    const pagina = `${new URL(baseURL!).origin}/${ADMIN}/login/`;

    // 1) Abre o formulário: recebe o cookie csrftoken e o token escondido no HTML.
    const formulario = await request.get(pagina);
    const token = (await formulario.text()).match(/name="csrfmiddlewaretoken" value="([^"]+)"/)?.[1];
    expect(token, 'token CSRF no formulário de login').toBeTruthy();

    // Usuário inexistente e aleatório: não loga ninguém e não bloqueia contas reais.
    const credenciais = { username: `e2e-https-${Date.now()}`, password: 'senha-errada' };

    // 2) Sem o token, o Django recusa (403) antes mesmo de olhar a senha.
    const semToken = await request.post(pagina, {
      form: credenciais,
      headers: { Referer: pagina },
      maxRedirects: 0,
    });
    expect(semToken.status()).toBe(403);

    // 3) Com o token e o Referer HTTPS, o CSRF passa: o Django confere a senha e
    //    devolve o formulário com erro (200). Um 403 aqui indicaria que o Django
    //    não confia na origem https://localhost (CSRF_TRUSTED_ORIGINS / proxy).
    const comToken = await request.post(pagina, {
      form: { ...credenciais, csrfmiddlewaretoken: token! },
      headers: { Referer: pagina },
      maxRedirects: 0,
    });
    expect(comToken.status(), await comToken.text()).toBe(200);
  });

  test('o Gunicorn (porta 8000) não fica exposto fora do Docker', async ({ playwright }) => {
    // Só o nginx publica portas no host. O backend fica na rede interna do compose,
    // então chamar a porta 8000 direto não pode funcionar.
    const direto = await playwright.request.newContext();
    try {
      await expect(direto.get('http://127.0.0.1:8000/api/health/', { timeout: 3_000 })).rejects.toThrow();
    } finally {
      await direto.dispose();
    }
  });
});
