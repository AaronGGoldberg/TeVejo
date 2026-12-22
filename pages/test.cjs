const { chromium } = require("../testes/e2e/node_modules/playwright");
const assert = require("node:assert/strict");
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROME });
  try {
    const page = await browser.newPage({
      viewport: { width: 390, height: 844 },
    });
    const url = process.env.SITE || "http://127.0.0.1:8081/TeVejo/";
    const errors = [];
    page.on("pageerror", (err) => errors.push(err.message));
    page.on("response", (r) => {
      if (r.status() >= 400) errors.push(r.url());
    });
    await page.route("**/*", (r) =>
      r.request().url().startsWith(url) ? r.continue() : r.abort(),
    );
    await page.goto(url);
    await page.waitForSelector("app-root > *");
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto(url + "#/sobre-nos");
    const photo = page.locator(".foto-gatilho");
    await photo.waitFor();
    assert(await photo.isDisabled());
    await page.click("#open");
    await page.getByRole("button", { name: "Moderação", exact: true }).click();
    await page.waitForFunction(
      () =>
        !!localStorage.getItem("tvpages_token") &&
        !document
          .querySelector("aside")
          ?.shadowRoot?.querySelector("dialog[open]"),
    );
    await page.waitForSelector("app-root > *");
    const counts = await page.evaluate(async () => {
      const api = (p, m = "GET", b) =>
        window.demoRequest(m, "/api/" + p + "/", b);
      const groups = await api("comunidades");
      const g = groups.find((g) => g.is_moderador);
      const path = "comunidades/" + g.id + "/postagens";
      const post = await api(path, "POST", {
        titulo: "Teste local",
        conteudo: "Mensagem de teste",
      });
      await api(path + "/" + post.id + "/curtir", "POST");
      await api(path + "/" + post.id + "/comentarios", "POST", {
        conteudo: "Resposta",
      });
      await api("conteudos/conteudo-educacional/1/favorito", "PUT");
      const data = await Promise.all(
        [
          "usuarios/perfis",
          "conteudos/conteudo-educacional",
          "guias",
          "comunidades/encontros",
        ].map((p) => api(p)),
      );
      return [groups.length, ...data.map((x) => x.length || x.count)];
    });
    console.log(counts);
    assert(counts.every((n) => n > 0));
    await page.reload();
    const post = await page.evaluate(
      async () =>
        (await window.demoRequest("GET", "/api/comunidades/1/postagens/"))[0],
    );
    assert.equal(post.comentarios.length, 1);
    assert(post.curtido_por_mim);
    for (const path of [
      "comunidades",
      "comunidades/1",
      "conteudo-educacional",
      "guias/1",
      "encontros",
      "perfil",
      "sobre-nos",
    ]) {
      await page.goto(url + "#/" + path);
      await page.waitForTimeout(450);
      console.log(path, (await page.locator("body").innerText()).slice(-90));
    }
    await photo.waitFor();
    assert(await photo.isEnabled());
    const gui = page.locator(".gui-voando");
    for (let n = 0; n < 6; n++) await photo.click();
    assert(await gui.isHidden());
    await photo.click();
    await gui.click();
    await page.getByRole("button", {name: "Prosseguir"}).click();
    await page.locator(".bastidores-etapas h3").first().waitFor({timeout: 4500});
    const story = require("../src/backend_django/principal/bastidores.json");
    assert.deepEqual(await page.locator(".bastidores-etapas h3").allTextContents(),
      story.capitulos.map(c => c.titulo));
    assert.equal(await page.locator(".bastidores-ferramenta").count(),
      story.grupos.flatMap(g => g.itens).length);
    console.log("Bastidores OK");
    console.log(errors.slice(0, 10));
    assert.equal(errors.length, 0);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
