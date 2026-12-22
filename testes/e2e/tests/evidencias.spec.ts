import { expect, test } from '@playwright/test';

/**
 * Evidência da Tarefa 4: print da aplicação funcionando via HTTPS.
 *
 * Abre uma tela que busca dados reais da API (navegador -> NGINX com TLS ->
 * Gunicorn/Django -> Postgres) e salva o print em e2e/evidencias/. No CI o
 * arquivo vira o artefato "evidencias-tarefa4" do workflow "HTTPS local".
 */
test('evidência: aplicação carregando dados da API via HTTPS', async ({ page, baseURL }) => {
  expect(new URL(baseURL!).protocol).toBe('https:');

  const chamadaApi = page.waitForResponse(
    (r) => /\/api\/conteudos\/conteudo-educacional\/?(\?.*)?$/.test(r.url()) && r.request().method() === 'GET',
  );
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto('/conteudo-educacional');

  const resposta = await chamadaApi;
  expect(resposta.url()).toMatch(/^https:\/\//);
  expect(resposta.status()).toBe(200);
  await expect(page.getByRole('heading', { name: 'Conteúdos educacionais' })).toBeVisible();

  console.log(`[evidência] página: ${page.url()} | API: ${resposta.url()} -> ${resposta.status()}`);
  await page.screenshot({ path: 'evidencias/app-https.png' });
});
