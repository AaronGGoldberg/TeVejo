export function textoSelecionadoNoConteudo(documento: Document): string {
  const selecao = documento.getSelection();
  const principal = documento.getElementById('main-content');
  if (
    !selecao ||
    !principal?.contains(selecao.anchorNode) ||
    !principal.contains(selecao.focusNode)
  ) {
    return '';
  }
  return selecao.toString().trim();
}
