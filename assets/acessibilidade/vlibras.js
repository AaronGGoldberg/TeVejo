(() => {
  const estado = document.getElementById('estado');

  // Só carrega o widget dentro do iframe com origem isolada.
  if (window.parent === window || window.origin !== 'null') {
    estado.textContent = 'Abra este recurso pelo painel Acessibilidade do TeVejo.';
    return;
  }

  // O widget só marca data-active="true" na primeira abertura e nunca desfaz.
  // Ao fechar, ele esconde o quadro (classe opacity-0) dentro do shadow root.
  function painelAberto() {
    const raiz = document.getElementById('vlibras-app-root');
    if (raiz?.dataset.active !== 'true') return false;
    const quadro = raiz.shadowRoot?.querySelector('.fixed.z-2147483647');
    return quadro instanceof HTMLElement && !quadro.classList.contains('opacity-0');
  }

  let aberto = false;
  let sombraObservada = null;
  const observador = new MutationObserver(sincronizarPainel);
  function sincronizarPainel() {
    const sombra = document.getElementById('vlibras-app-root')?.shadowRoot;
    if (sombra && sombra !== sombraObservada) {
      sombraObservada = sombra;
      observador.observe(sombra, {
        subtree: true,
        childList: true,
        attributes: true,
        attributeFilter: ['class'],
      });
    }
    const ativo = painelAberto();
    if (ativo === aberto) return;
    aberto = ativo;
    document.body.classList.toggle('vlibras-aberto', aberto);
    window.parent.postMessage({ tipo: 'tevejo-vlibras-painel', aberto }, '*');
    if (!aberto) {
      window.clearInterval(espera);
      pedidoAtual++;
    }
  }
  observador.observe(document.body, {
    subtree: true,
    childList: true,
    attributes: true,
    attributeFilter: ['data-active'],
  });

  const conteudo = document.querySelector('main');
  const trecho = document.getElementById('trecho');
  let espera;
  let pedidoAtual = 0;
  let traduzindo = false;

  function oferecerTraducaoManual() {
    trecho.hidden = false;
    estado.textContent =
      'Se o avatar não abriu, use o ícone azul. Depois, clique no texto para traduzir.';
  }

  function iniciarTraducao(texto) {
    window.clearInterval(espera);
    const pedido = ++pedidoAtual;
    conteudo.hidden = false;
    trecho.hidden = true;
    trecho.textContent = texto;
    estado.textContent = 'Preparando o avatar…';

    const prazo = Date.now() + 20000;
    let abriu = false;
    espera = window.setInterval(async () => {
      const ativo = painelAberto();
      const jogador = window.vlibras;
      // Quando a saudação começa, o trecho já pode tomar o lugar dela.
      const avatarPronto =
        jogador?.isLoaded && (jogador.isWelcomeFinished || jogador.status === 'playing');
      if (ativo && avatarPronto && typeof jogador.translateAndPlay === 'function' && !traduzindo) {
        window.clearInterval(espera);
        traduzindo = true;
        try {
          await jogador.translateAndPlay(texto);
          if (pedido === pedidoAtual) conteudo.hidden = true;
        } catch {
          if (pedido === pedidoAtual) oferecerTraducaoManual();
        } finally {
          traduzindo = false;
        }
        return;
      }

      const botao = window.VLibrasWidget?.initBtn;
      if (!ativo && !abriu && botao instanceof HTMLElement) {
        abriu = true;
        botao.click();
      }
      if (Date.now() >= prazo) {
        window.clearInterval(espera);
        oferecerTraducaoManual();
      }
    }, 150);
  }

  window.addEventListener('message', (evento) => {
    if (evento.source !== window.parent || evento.origin !== window.location.origin) return;

    const mensagem = evento.data;
    if (mensagem?.tipo !== 'tevejo-vlibras-trecho' || typeof mensagem.texto !== 'string') return;

    const texto = mensagem.texto.trim();
    if (texto.length > 0 && texto.length <= 1000) {
      iniciarTraducao(texto);
    }
  });

  const erro = 'O VLibras não carregou. Desative e ative o recurso para tentar de novo.';
  const limite = window.setTimeout(() => {
    estado.textContent = erro;
  }, 12000);
  const script = document.createElement('script');
  script.src = 'https://vlibras.gov.br/app/vlibras-plugin.js';
  script.async = true;
  script.referrerPolicy = 'no-referrer';
  script.onerror = () => {
    window.clearTimeout(limite);
    estado.textContent = erro;
    window.parent.postMessage({ tipo: 'tevejo-vlibras-erro' }, '*');
  };
  script.onload = () => {
    // O script oficial inicializa automaticamente o botão e o avatar.
    window.clearTimeout(limite);
    if (!trecho.textContent) estado.textContent = 'Aguardando o trecho selecionado.';
  };
  document.body.append(script);
})();
