# CDU-033 — Consultar Guias e Rotinas Visuais

**Ator principal** — Visitante (sem login) ou convivente. O curador também usa a aba como qualquer leitor.

**Atores secundários** — Curador (escreve e publica os guias, CDU-034).

**Objetivo** — Encontrar um passo a passo visual, em cartões curtos com ilustração, para três necessidades: **se preparar** para uma situação (ônibus, consulta, festa, escola nova), **organizar uma rotina** que se repete, ou saber **o que fazer agora** diante de algo que está acontecendo.

**Pré-condições** — Nenhuma para ler. Só aparecem os guias **publicados** (CDU-034).

**Pós-condição** — Favoritos ficam na conta e aparecem no próprio perfil. O progresso fica na conta após o login ou no navegador durante a visita.

## Os três caminhos

| Caminho | Para quê | Como o guia se comporta |
| --- | --- | --- |
| **Quero me preparar** | Antecipar uma situação. | Mostra a sequência, o que pode mudar e como comunicar uma necessidade, pedir ajuda ou fazer uma pausa. |
| **Quero organizar uma rotina** | Sequências que se repetem (arrumar a mochila, rotina da noite). | Cada cartão tem uma caixa de marcar, há uma barra de progresso e dá para retomar de onde parou. |
| **Aconteceu agora. O que eu faço?** | Algo está acontecendo neste momento. | Abre direto no cartão **Por onde começar**. O selo de foco diz se o guia trata de **risco real à segurança**, de **sinal de desconforto** ou da **reação das pessoas ao redor**. |

## Fluxo principal — Escolher um caminho e ler o guia

| Etapa | Ação do ator | Resposta do sistema |
| --- | --- | --- |
| 1 | Em **Conteúdos Educacionais**, seleciona a aba **Guias e Rotinas Visuais** (ou abre `/conteudo-educacional?aba=guias`). | Mostra, no topo, o bloco **Aconteceu agora. O que eu faço?** com o campo de busca; abaixo, os três caminhos, a faixa **Seus favoritos** (se houver) e a grade de guias, cada um com o selo do caminho e, no “Aconteceu agora”, o do foco. |
| 2 | Seleciona **Quero me preparar** ou **Quero organizar uma rotina**. | Filtra a grade pelo caminho escolhido. Selecionar de novo tira o filtro. |
| 3 | Abre um guia. | Abre `/guias/:id` com o título, o resumo e os cartões. Cada cartão traz a ilustração, um título curto, o texto e o botão **Ouvir**. |
| 4 | Escolhe o modo de leitura: **Ver tudo** ou **Um cartão por vez**. | Mostra todos os cartões em lista, ou um cartão de cada vez com **Anterior** e **Próximo**. A escolha fica guardada no navegador. Com o movimento reduzido ligado (CDU-029), a troca de cartão não é animada. |
| 5 | Opcionalmente, seleciona **Ouvir** em um cartão. | Lê o título e o texto do cartão em voz alta. |
| 6 | Se estiver logado, pode selecionar **Favoritar**. | O guia passa a aparecer em **Seus favoritos** e o botão muda para **Nos favoritos**. Selecionar de novo tira dos favoritos. O visitante recebe um link para entrar. |
| 7 | Rola até o fim do guia. | Mostra a seção **Fontes e revisão**: as fontes (título, organização, link e o que cada uma sustenta), para quem o guia se aplica e onde precisa de adaptação, as divergências entre fontes (se houver) e quem revisou, com a indicação de participação de pessoa autista e de revisão profissional. |

## Fluxo alternativo I — Aconteceu agora (busca em linguagem comum)

| Etapa | Ação do ator | Resposta do sistema |
| --- | --- | --- |
| 1.1 | No campo **Descreva o que está acontecendo**, escreve com as próprias palavras, por exemplo “meu filho começou a pular no ônibus”. | Busca enquanto a pessoa digita, sem diferenciar acentos nem maiúsculas e ignorando palavras vazias (“o”, “meu”, “agora”). As frases de busca cadastradas pelo curador pesam mais que o título, e o título pesa mais que o resto do texto. |
| 1.2 | — | Mostra **de cara** o cartão **Por onde começar** do melhor resultado, com o botão **Ver o passo a passo**. Os demais resultados aparecem abaixo, numa lista curta (“Não é bem isso? Veja também:”). |
| 1.3 | Seleciona **Ver o passo a passo**. | Abre o guia já no primeiro cartão, em destaque, com o aviso “Se alguém se machucou ou corre perigo agora, ligue para o SAMU (192) ou os Bombeiros (193).”. Segue a partir da etapa 4 do fluxo principal. |

## Fluxo alternativo II — Seguir uma rotina

| Etapa | Ação do ator | Resposta do sistema |
| --- | --- | --- |
| 2.1 | Abre um guia do caminho **Quero organizar uma rotina**. | Mostra uma caixa de marcar em cada cartão e a barra de progresso (por exemplo, “2 de 5 feitos”). |
| 2.2 | Marca os passos que já fez. | Atualiza a barra e guarda o progresso (na conta ou no navegador, ver a pós-condição). |
| 2.3 | Sai e volta depois ao guia. | Mostra **Continuar de onde parei**, que leva ao primeiro passo ainda não feito. |
| 2.4 | Opcionalmente, seleciona **Recomeçar**. | Desmarca todos os passos e volta ao primeiro cartão. |

## Fluxo alternativo III — Entrar na conta depois de usar como visitante

Ao fazer login (CDU-001), o progresso das rotinas guardado no navegador é enviado para a conta uma vez. Favoritos que já estavam na conta continuam disponíveis.

## Fluxo de exceção

| Situação | Resposta |
| --- | --- |
| Busca sem resultado | “Ainda não temos um guia para “…”. Tente outras palavras. Se alguém corre risco agora, ligue para o SAMU (192) ou os Bombeiros (193).”. Os três caminhos continuam visíveis logo abaixo, como sugestão. |
| Falha ao buscar | “Não foi possível buscar agora. Tente de novo.” |
| Guia em rascunho, aberto por quem não é o autor (inclusive por link direto) | “Guia não encontrado.” (HTTP 404). O rascunho não é revelado. |
| Guia inexistente | “Guia não encontrado.” (HTTP 404). |
| Falha de rede ao salvar o progresso (logado) | A marcação volta ao que estava e aparece “Não foi possível salvar o seu progresso. Verifique a conexão e tente de novo.”. |
| Falha de rede ao favoritar (logado) | O botão volta ao que estava e aparece “Não foi possível salvar o favorito. Tente de novo.”. |
| O curador mudou os cartões de uma rotina | O progresso salvo daquela rotina deixa de valer e a pessoa recomeça do primeiro cartão. |

## Contrato da API

| Operação | Resposta |
| --- | --- |
| `GET /api/guias/?caminho=rotina` | Lista os guias publicados do caminho (`preparar`, `rotina` ou `aconteceu`). Cada item traz `primeiro_passo` e, para quem está logado, `favoritado_por_mim`. |
| `GET /api/guias/?busca=pulando no ônibus` | Os guias publicados ordenados pela relevância; os sem relação ficam de fora. |
| `GET /api/guias/12/` | O guia com os cartões, as fontes, os campos de revisão e, para quem está logado, `meu_progresso`. HTTP 404 para rascunho de outra pessoa. |
| `PUT` / `DELETE /api/guias/12/favorito/` | HTTP 204. Adicionar e remover são operações separadas (repetir não desfaz nada). Exige login (HTTP 401). |
| `GET /api/guias/favoritos/` | Os guias favoritos da conta. Exige login. |
| `GET` / `PUT /api/guias/12/progresso/` com `passos_concluidos` (ids dos cartões) e `passo_atual` | HTTP 200 com o progresso salvo. Só para guias do caminho `rotina` (HTTP 400 nos demais). Exige login. |

## Privacidade (LGPD)

Favoritos e progresso são da própria pessoa: ninguém mais os vê, nem o curador que escreveu o guia. Durante a visita, apenas o progresso pode ser guardado no navegador (`tevejo-guias-progresso`). Se a conta for excluída pelo CDU-021, os favoritos e o progresso são removidos junto.
