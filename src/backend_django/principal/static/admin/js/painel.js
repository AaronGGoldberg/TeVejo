(() => {
  const search = document.getElementById('tv-search');
  if (!search) return;
  const normalizar = texto => texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
  search.addEventListener('input', () => {
    const busca = normalizar(search.value);
    let resultados = 0;
    for (const area of document.querySelectorAll('[data-area]')) {
      let visiveis = 0;
      for (const linha of area.querySelectorAll('[data-model]')) {
        linha.hidden = !normalizar(area.dataset.area + ' ' + linha.dataset.model).includes(busca);
        if (!linha.hidden) visiveis++;
      }
      area.hidden = visiveis === 0;
      resultados += visiveis;
    }
    document.getElementById('tv-no-results').hidden = resultados !== 0;
  });
})();
