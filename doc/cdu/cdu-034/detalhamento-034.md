# CDU-034 — Manter Guia Visual

**Ator principal** — Curador.

**Atores secundários** — Visitante e convivente (leem o guia publicado, CDU-033).

**Objetivo** — Escrever, publicar, atualizar e retirar do ar os guias da aba **Guias e Rotinas Visuais** (CDU-033), pelo editor do próprio app, deixando claro de onde vem cada orientação e quem revisou. Os guias são escritos por curadores: o TeVejo **não** tem função de inteligência artificial que gere guias.

**Pré-condições** — O curador está autenticado. Para editar, publicar, despublicar ou excluir, precisa ser o **autor** do guia.

**Pós-condição** — O guia fica como **rascunho** (só o autor vê) ou **publicado** (todos veem). O próprio curador publica: não há etapa de aprovação por outra pessoa.

## O que o editor pede

| Parte | Campos |
| --- | --- |
| **Sobre o guia** | **Caminho** (Quero me preparar, Quero organizar uma rotina ou Aconteceu agora); **foco** (só no “Aconteceu agora”, ver abaixo); **título** (de 5 a 120 letras); **resumo** (de 10 a 300); **Como as pessoas descrevem essa situação** (frases de busca, uma por linha, até 1.500 letras: é com elas que a busca do “Aconteceu agora” encontra o guia); a marcação **Este guia envolve saúde ou segurança**. |
| **Cartões** (de 1 a 15, em ordem) | **Tipo**: Passo, Por onde começar, O que pode mudar, Comunicar uma necessidade, Opção de apoio, O que evitar ou Quando procurar ajuda; **título curto** (até 60 letras); **O que fazer** (até 220 letras); **ilustração**, escolhida numa grade da biblioteca de ilustrações do TeVejo, com prévia do cartão. |
| **Fontes e revisão** | **A quem se aplica e onde precisa de adaptação** (até 600 letras); **fontes** (até 12), cada uma com título, organização, link, tipo (órgão público de saúde ou educação, universidade, programa especializado em TEA, estudo científico, organização liderada por pessoas autistas, acessibilidade e comunicação ou relato de experiência) e **o que esta fonte sustenta no guia**; **Quando as fontes discordam** (as opções e o contexto de cada uma, até 1.500 letras); **Quem revisou**; **A revisão teve participação de pessoas autistas**; **Passou por revisão de profissional qualificado**, com área e registro, se houver. |

### O foco do “Aconteceu agora”

O foco diz que tipo de situação o guia trata, e por isso **muda o passo a passo**:

| Foco | Quando usar | O que o passo a passo prioriza |
| --- | --- | --- |
| **Risco real à segurança** | Pode haver queda, ferimento ou acidente (por exemplo, a pessoa se movimenta no ônibus em movimento). | Primeiro a segurança no ambiente (sentar, segurar, afastar do perigo); só depois o resto. |
| **Sinal de desconforto** | A pessoa está sobrecarregada ou angustiada (barulho, luz, multidão). | Reduzir o que incomoda e oferecer apoio (fone abafador, cantinho calmo, pausa). |
| **Reação das pessoas ao redor** | O comportamento é seguro e o peso vem dos olhares e comentários. | Lidar com a pressão social e preservar a dignidade da pessoa autista, sem interromper o que não oferece risco. |

## Regras de publicação

Um guia só fica público se:

1. tiver pelo menos **2 cartões** e pelo menos **1 fonte**;
2. no **Aconteceu agora**, tiver o **foco** escolhido e o **primeiro cartão** for do tipo **Por onde começar** (é esse cartão que aparece de cara na busca);
3. se estiver marcado **Este guia envolve saúde ou segurança**, tiver **revisão profissional**.

Um rascunho pode ser salvo incompleto (basta título, resumo e 1 cartão). Um guia já publicado continua sujeito às regras a cada alteração.

## Fluxo principal — Criar e publicar um guia

| Etapa | Ação do curador | Resposta do sistema |
| --- | --- | --- |
| 1 | Na aba **Guias e Rotinas Visuais**, seleciona **Criar guia**. | Abre o editor em `/guias/novo`. |
| 2 | Escolhe o caminho e, no “Aconteceu agora”, o foco. | Mostra a explicação do foco escolhido. Nos outros caminhos, o foco não aparece. |
| 3 | Preenche título, resumo e frases de busca. | Mostra o contador de letras de cada campo. |
| 4 | Monta os cartões: **Adicionar cartão**, escolhe o tipo, escreve o título curto e o texto, escolhe a ilustração. Reordena com **Subir** e **Descer** e remove o que não quer. | Mostra a prévia do cartão como ele vai aparecer para o leitor. Sempre resta pelo menos 1 cartão. |
| 5 | Preenche **Fontes e revisão** (**Adicionar fonte** para cada fonte). | — |
| 6 | Seleciona **Salvar e publicar**. | Valida os campos e as regras de publicação, grava o guia com a autoria e a data de publicação e abre o guia publicado (`/guias/:id`). |

## Fluxo alternativo I — Salvar rascunho

Na etapa 6, o curador seleciona **Salvar rascunho**. O guia é gravado sem checar as regras de publicação e aparece “Rascunho salvo. Só você consegue ver este guia até publicá-lo.”. O rascunho aparece em **Meus rascunhos** na aba (só para o autor) e, no detalhe, com o selo **Rascunho, só você vê**.

## Fluxo alternativo II — Editar um guia

O autor abre o guia e seleciona **Editar guia** (ou o título em **Meus rascunhos**). O editor abre em `/guias/:id/editar` com os dados atuais. Num rascunho, os botões são **Salvar e publicar** e **Salvar rascunho**; num guia publicado, **Salvar alterações**. Ao salvar, os cartões e as fontes são substituídos pela lista nova, de uma vez. Se os cartões mudarem, o progresso que as pessoas tinham naquela rotina deixa de valer (CDU-033).

## Fluxo alternativo III — Despublicar

Num guia publicado, o autor seleciona **Voltar a rascunho**. O guia sai da lista pública e aparece “O guia voltou a ser rascunho e saiu da lista pública.”. Os favoritos de quem usava o guia continuam guardados, mas o guia só volta a aparecer quando for publicado de novo.

## Fluxo alternativo IV — Excluir

O autor seleciona **Excluir guia**. O sistema pede confirmação: “Excluir apaga o guia, os favoritos e o progresso de quem usa. Não dá para desfazer.”. Ao confirmar **Excluir**, o guia é apagado e o curador volta à aba **Guias e Rotinas Visuais**.

## Fluxo de exceção

| Situação | Resposta |
| --- | --- |
| Título com menos de 5 letras | “O título deve ter pelo menos 5 caracteres.” |
| Resumo com menos de 10 letras | “O resumo deve ter pelo menos 10 caracteres.” |
| Nenhum cartão, ou mais de 15 | “Adicione pelo menos 1 cartão.” / “Use no máximo 15 cartões.” |
| Cartão sem título, texto ou ilustração | “Cartão N: escreva o título e o texto.” / “Cartão N: escolha uma ilustração.” |
| Mais de 12 fontes, ou fonte sem título | “Use no máximo 12 fontes.” / “Fonte N: informe o título.” |
| Foco num caminho que não é o “Aconteceu agora” | “O foco só se aplica ao caminho "Aconteceu agora".” |
| Publicar com menos de 2 cartões | “O guia precisa de pelo menos 2 cartões.” |
| Publicar sem fonte | “Inclua pelo menos 1 fonte em "Fontes e revisão".” |
| “Aconteceu agora” sem foco | “No "Aconteceu agora", diga o foco: risco real, desconforto ou reação das pessoas ao redor.” |
| “Aconteceu agora” cujo 1º cartão não é “Por onde começar” | “No "Aconteceu agora", o primeiro cartão deve ser "Por onde começar".” |
| Envolve saúde ou segurança sem revisão profissional | “Guias que envolvem saúde ou segurança precisam de revisão profissional.” |
| Alteração que deixaria um guia publicado fora das regras | A alteração inteira é recusada com o motivo, e o guia continua como estava. |
| Curador que não é o autor abre o editor | “Só quem criou o guia pode editá-lo.” (a API responde HTTP 403 a qualquer alteração). |
| Rascunho de outro curador | HTTP 404: o rascunho não é revelado. |
| Quem não é curador | O editor não abre; a API responde HTTP 403 (HTTP 401 sem login). |
| Falha técnica ao salvar | “Não foi possível salvar o guia. Tente novamente.” |

## Contrato da API

| Operação | Resposta |
| --- | --- |
| `POST /api/guias/` com os campos do guia, `passos` (lista de cartões com `tipo`, `titulo`, `texto` e `ilustracao`) e `fontes` | HTTP 201. O guia nasce como rascunho. Só curadores. |
| `PATCH` / `PUT /api/guias/12/` | HTTP 200. `passos` e `fontes`, quando enviados, substituem a lista inteira. Só o autor. |
| `DELETE /api/guias/12/` | HTTP 204. Só o autor. |
| `POST /api/guias/12/publicar/` | HTTP 200 com o guia publicado, ou HTTP 400 com `publicacao`: a lista de regras que faltam cumprir. Só o autor. |
| `POST /api/guias/12/despublicar/` | HTTP 200 com o guia de volta a rascunho. Só o autor. |
| `GET /api/guias/?meus=1` | Os guias do curador, inclusive os rascunhos. |

## Responsabilidade do conteúdo

O curador responde pelo que publica. A seção **Fontes e revisão** fica visível para todos no fim do guia, para que o leitor saiba de onde vem cada orientação, a quem ela se aplica e quem a revisou. Guias de demonstração (criados pelo `popular_banco`) dizem em **Quem revisou** que precisam da revisão da curadoria do TeVejo antes de uso real.
