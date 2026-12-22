import { expect, test } from '@playwright/test';

/**
 * Teste ponta a ponta de saúde: navegador -> nginx (frontend) -> Django (backend) -> Postgres.
 *
 * Roda contra qualquer ambiente pelo BASE_URL:
 *   local (docker compose):  BASE_URL=https://localhost npm test
 *   Azure:                   BASE_URL=https://<app>.azurewebsites.net npm test
 */

test.describe('Healthcheck TeVejo', () => {
  test('frontend (nginx) está no ar', async ({ request }) => {
    const resposta = await request.get('/healthz');
    expect(resposta.status()).toBe(200);
  });

  test('frontend alcança o backend e o backend alcança o banco', async ({ request }) => {
    // /api/health/ passa pelo proxy reverso do nginx até o Django, que faz SELECT 1 no banco.
    const resposta = await request.get('/api/health/');
    expect(resposta.status(), await resposta.text()).toBe(200);
    expect(await resposta.json()).toMatchObject({ status: 'ok', banco: 'ok' });
  });

  test('a página inicial carrega o app Angular', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveTitle(/TeVejo/);
    await expect(page.locator('app-root')).not.toBeEmpty();
  });

  test('a tela de conteúdos busca dados reais da API pelo navegador', async ({ page }) => {
    // Espera a chamada que o Angular faz ao backend ao abrir a tela.
    const chamadaApi = page.waitForResponse(
      (r) => /\/api\/conteudos\/conteudo-educacional\/?(\?.*)?$/.test(r.url()) && r.request().method() === 'GET',
    );
    await page.goto('/conteudo-educacional');

    const resposta = await chamadaApi;
    expect(resposta.status()).toBe(200);
    expect(Array.isArray(await resposta.json())).toBe(true);

    await expect(page.getByRole('heading', { name: 'Conteúdos educacionais' })).toBeVisible();
    // Contador "N conteúdo(s) encontrado(s)": só aparece quando a API respondeu sem erro.
    await expect(page.getByText(/^\s*\d+\s+conteúdos?\s+encontrados?\s*$/)).toBeVisible();
    await expect(page.getByRole('alert')).toHaveCount(0);
  });
});


test('HTTPS local preserva caminho e consulta e envia HSTS', async ({ request, baseURL }) => {
  test.skip(!['https://localhost', 'https://127.0.0.1'].includes(new URL(baseURL!).origin));
  const destino = new URL('/api/health/?teste=tls', baseURL);
  const resposta = await request.get(destino.href.replace('https:', 'http:'), { maxRedirects: 0 });
  expect(resposta.status()).toBe(301);
  expect(resposta.headers().location).toBe(destino.href);
  const segura = await request.get(destino.href, { maxRedirects: 0 });
  expect(segura.status()).toBe(200);
  expect(segura.headers()['strict-transport-security']).toMatch(/max-age=[1-9]/);
});
