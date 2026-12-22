# CDU-029 — Ajustar Acessibilidade

- **Autor**: Aaron Goldberg
- **Ator principal**: Usuário (visitante, convivente ou curador)
- **Atores secundários**: VLibras.
- **Resumo**: Esse caso de uso descreve como o usuário muda a aparência do TeVejo para facilitar a leitura e reduzir distrações. A página também reúne opções de leitura em voz alta e tradução em Libras.
- **Pré-condição**: Nenhuma. A página de acessibilidade é pública.
- **Pós-Condição**: As preferências de aparência são aplicadas ao TeVejo e ficam guardadas no navegador.

## Fluxo Principal - Ajustar a aparência do TeVejo

| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 1 - O usuário abre "Acessibilidade". | |
| | 2 - O sistema mostra os ajustes de contraste, tamanho e espaçamento do texto, redução de animações e destaque de links. |
| 3 - O usuário escolhe um ou mais ajustes. | |
| | 4 - O sistema aplica os ajustes na hora e guarda as escolhas no navegador. |
| 5 - O usuário abre outra página do TeVejo ou atualiza a tela. | |
| | 6 - O sistema aplica as preferências escolhidas anteriormente. |

## Fluxo Alternativo I - Restaurar os ajustes

| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 1.1 - O usuário escolhe "Restaurar ajustes". | |
| | 1.2 - O sistema limpa as preferências salvas e volta aos ajustes padrão, respeitando a preferência de redução de movimento do dispositivo. |

## Fluxo Alternativo II - Ouvir um trecho

| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 2.1 - O usuário escolhe "Ouvir exemplo" ou ativa a leitura de trechos, seleciona um texto do conteúdo da página e escolhe "Ler trecho". | |
| | 2.2 - O sistema lê o trecho com uma voz local em português, se o navegador tiver uma disponível. |
| 2.3 - O usuário pede para parar a leitura. | |
| | 2.4 - O sistema interrompe a leitura. Quando não há voz local em português disponível, o sistema informa que a leitura está indisponível. |

## Fluxo Alternativo III - Traduzir um trecho em Libras

| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 3.1 - O usuário ativa o VLibras na página de acessibilidade. | |
| | 3.2 - O sistema exibe o botão do VLibras, que continua disponível ao navegar pelo TeVejo. |
| 3.3 - O usuário seleciona um texto público no conteúdo principal e escolhe "Traduzir em Libras". | |
| | 3.4 - O sistema abre o avatar do VLibras e inicia a tradução do trecho selecionado. Se a opção automática falhar, o sistema mostra como traduzir manualmente. |
| 3.5 - O usuário recolhe o quadro ou desativa o VLibras em "Acessibilidade". | |
| | 3.6 - Se o usuário recolher o quadro, o botão continua disponível. Se desativar, o sistema remove o botão. |
