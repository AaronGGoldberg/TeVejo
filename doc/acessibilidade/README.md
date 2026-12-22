# Acessibilidade no TeVejo

Criei uma página de acessibilidade para cada pessoa ajustar o TeVejo do seu jeito. Dá para aumentar o texto, melhorar o contraste, aumentar o espaçamento, destacar os links e reduzir as animações. As escolhas ficam no navegador e dá para voltar ao padrão quando quiser. Os ajustes do TeVejo funcionam sem assinatura.

O Gui apresenta a página durante o tour e a Central de ajuda explica como usar os ajustes. O fluxo está no [CDU029](../cdu/cdu-029/detalhamento-029.md).

## Ferramentas usadas

- **VLibras** faz a tradução automática de português para Libras. Depois de ativar o recurso na página de acessibilidade, o botão fica disponível enquanto a pessoa navega pelo TeVejo. A tradução usa o trecho que a pessoa escolheu. Ao pedir a tradução, esse texto é enviado ao serviço do Gov.br. Evite selecionar dados pessoais. [Página do VLibras no Gov.br](https://www.gov.br/governodigital/pt-br/acessibilidade-e-usuario/vlibras)
- **Leitura em voz alta do TeVejo** usa a API de voz do navegador e só funciona quando há uma voz local em português. A pessoa escolhe o trecho e pode parar a leitura.

## Como testar

1. Rode o frontend como está no [README do projeto](../../README.md) e abra `/acessibilidade`. Dá para abrir a página sem login.
2. Mude o tamanho do texto ou o contraste, abra outra página e atualize. Confira se o ajuste continua aplicado. Volte e escolha **Restaurar ajustes**.
3. Escolha **Ouvir exemplo** ou use **Ativar leitura de trechos**. Com a opção ativa, selecione um texto do conteúdo da página e escolha **Ler trecho**. Use **Parar leitura** para interromper. Se o dispositivo não tiver voz local em português, a página avisa.
4. Pesquise por **acessibilidade** na Central de ajuda e use o atalho. Com uma conta, abra também o tour do Gui para ver a apresentação dos ajustes.
5. Ative o VLibras e abra outra página do TeVejo. Selecione um trecho do conteúdo e escolha **Traduzir em Libras**. O avatar abre e começa a tradução. Se a opção automática falhar, siga a instrução no quadro para usar o modo manual. Recolha o quadro para seguir navegando ou desative o recurso em **Acessibilidade**.
