# Avaliação Empírica Consolidada e Comparação com a Inspeção

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN  
**Data de consolidação:** 29/11/2026  
**Equipe:** Aaron Guerra Goldberg, Fernando Yuri, João Pedro Dantas, Lorrany Fagundes, Manoel Pinto Junior e Ramon Couto

Este documento tem duas entregas:

1. **Relatório consolidado da avaliação empírica**, com todas as sessões de teste da equipe no formato do modelo individual e a totalização dos problemas no final.
2. **Tabela comparativa** dos problemas encontrados na avaliação por inspeção (Lista EURECA) e na avaliação empírica, ordenada por prioridade, com os totais, o gráfico e as considerações da equipe.

O que ainda não foi feito está marcado como **PENDENTE**.

---

# Parte 1 — Avaliação empírica consolidada

## 1. Situação das sessões

O roteiro pede que cada integrante conduza pelo menos uma sessão como condutor principal e que a equipe tenha, no mínimo, cinco participantes.

| Sessão | Condutor | Participante | Data | Modalidade | Registro | Situação |
| :---: | --- | --- | --- | --- | --- | --- |
| S1 | Aaron Guerra Goldberg | Johann | 29/11/2026 | Remota (Google Meet) | [Relatório individual do Aaron](avaliacao-empirica-aaron.md) | Concluída |
| S2 | Ramon Couto | Andressa | 29/11/2026 | Remota (Google Meet), gravada | [Relatório individual do Ramon](avaliacao-empirica-ramon.md) | Concluída |
| S3 | Fernando Yuri | — | — | — | — | **PENDENTE** |
| S4 | João Pedro Dantas | — | — | — | — | **PENDENTE** |
| S5 | Lorrany Fagundes | — | — | — | — | **PENDENTE** |
| S6 | Manoel Pinto Junior | — | — | — | — | **PENDENTE** |

**Andamento:** 2 de 6 sessões concluídas e 2 de 5 participantes mínimos. Faltam pelo menos 3 participantes e uma sessão de cada um dos 4 integrantes listados acima.

## 2. Sessões realizadas

### Sessão S1 — Aaron / Johann

O registro completo está no [relatório individual do Aaron](avaliacao-empirica-aaron.md), e aqui fica só o resumo para a consolidação.

- **Equipe e ambiente:** responsável Aaron Guerra Goldberg, recrutador Ramon Couto, sessão remota no Google Meet.
- **Perfil do participante:** profissional formado em tecnologia, familiarizado com interfaces, buscas e formulários. Primeiro contato com o TeVejo, proximidade alta com o avaliador, classificado como apoiador.
- **Tarefas:** (1) achar material sobre autismo e a fonte, **concluída**; (2) achar o grupo de direitos e descobrir como participar, **ação identificada**; (3) procurar um encontro, **parcial**, porque a página redirecionou para o login; (4) descobrir como ajustar a leitura, **opções localizadas**.
- **Questionário final:** achou as tarefas fáceis, ficou satisfeito e considerou as informações claras. Gostou da história da oficina e da fonte original nos artigos. O que menos gostou foi não conseguir ver a agenda de encontros antes de criar conta.
- **Problemas:** 3, sendo 2 de gravidade média e 1 de gravidade baixa (ver seção 3).

### Sessão S2 — Ramon / Andressa

- **Equipe e ambiente:** condutor e recrutador Ramon Couto, sessão remota no Google Meet com a participante compartilhando a tela. Gravada das 18h29 às 18h41 (12 min).
- **Perfil do participante:** primeiro contato com o TeVejo, sem conta prévia, usa navegador e formulários sem dificuldade. **PENDENTE:** idade, escolaridade, ocupação, relação com o TEA e proximidade com o condutor.
- **Tarefas:**

| Tarefa | Resultado |
| --- | --- |
| 1. Criar uma conta | Concluída, com dificuldade na confirmação de senha (cerca de 1 min) |
| 2. Conhecer o site pelo guia condutor | Concluída |
| 3. Criar uma comunidade | Concluída sem ajuda |
| 4. Participar de uma comunidade e publicar | Concluída |
| 5. Curtir e comentar em outra comunidade | Concluída com ajuda: a curtida não funcionava antes de participar |
| 6. Consultar os encontros | Concluída com ajuda para abrir o cartão |
| 7. Criar um encontro on-line | Concluída com ajuda: não sabia o que pôr no link da reunião |
| 8. Ver o próprio perfil | Concluída |

- **Questionário final:** achou fácil ("Tranquilo") e disse não ter visto nenhum problema. Satisfação, clareza e o que mais e menos gostou ficaram **PENDENTES**, porque não foram perguntados.
- **Problemas:** 5, sendo 2 de gravidade média e 3 de gravidade baixa (ver seção 3).
- **Limite da sessão:** o condutor deu as instruções passo a passo, o que reduziu a chance de observar erros de navegação. Nas próximas sessões, ler a tarefa e deixar o participante tentar sozinho, pensando em voz alta.

### Sessões S3 a S6 — **PENDENTES**

Cada sessão deve ser registrada no mesmo modelo: equipe e ambiente, perfil do participante, registro das tarefas, questionário final, problemas encontrados e cobertura. Quando forem feitas, entram na tabela da seção 1 e na totalização abaixo.

## 3. Totalização dos problemas das sessões

Quando o mesmo problema apareceu em mais de uma sessão, ele foi contado como **um problema distinto**, com a quantidade de ocorrências indicada.

| ID | Problema distinto | Tela | Sessões | Ocorrências | Gravidade | Esforço |
| :---: | --- | --- | :---: | :---: | :---: | :---: |
| E1 | Exigências de "Participar" não são informadas: visitante vê o botão sem saber que precisa de conta (S1), e membro não participante clica em curtir sem efeito nem aviso (S2) | Comunidades | S1, S2 | **2** | Média | Baixo |
| E2 | Encontros, Discussões públicas e Mapa de serviços levam ao login sem avisar antes que exigem conta | Menu / Encontros | S1 | 1 | Média | Baixo |
| E3 | Links dos cartões de Conteúdos têm nome acessível muito longo (título, resumo, autoria, fonte e data), o que alonga a leitura por leitor de tela | Conteúdos | S1 | 1 | Média | Baixo |
| E4 | Confirmação de senha falha várias vezes, a regra de senha é vaga e não mostra o que já foi atendido | Cadastro | S2 | 1 | Média | Baixo |
| E5 | "Link da reunião" do encontro on-line só aparece como obrigatório depois de salvar e não explica de onde tirar o link | Criar encontro | S2 | 1 | Baixa | Baixo |
| E6 | Área de imagem de capa, opcional, ocupa a primeira dobra e empurra os campos obrigatórios | Criar encontro | S2 | 1 | Baixa | Baixo |
| E7 | Cartão de encontro só abre pelo título, sem indicar que é expansível | Encontros | S2 | 1 | Baixa | Baixo |

**Totais da avaliação empírica (S1 e S2):**

| Indicador | Valor |
| --- | :---: |
| Sessões concluídas | 2 de 6 (**4 pendentes**) |
| Ocorrências registradas | 8 |
| Problemas distintos | **7** |
| Gravidade alta | 0 |
| Gravidade média | 4 |
| Gravidade baixa | 3 |
| Problemas que apareceram em mais de uma sessão | 1 (E1) |

---

# Parte 2 — Resultado consolidado: Avaliação Heurística × Avaliação Empírica

A inspeção (Lista EURECA, agosto de 2026) registrou **133 incidências** entre os 6 avaliadores, muitas repetidas entre eles ([relatório da inspeção](inspecao-eureca.md)). Para comparar com os testes, as incidências foram agrupadas em **problemas distintos** a partir da síntese do relatório consolidado e da lista individual do Ramon. Os problemas da inspeção que já estavam corrigidos na versão testada em novembro aparecem marcados como *corrigido*.

## Decisões projetuais (ordenadas por prioridade)

Critério de prioridade: primeiro a gravidade (Alta > Média > Baixa). Com a mesma gravidade, vêm antes os problemas confirmados pelos dois métodos e, depois, os de menor esforço.

| N | Problema | Onde foi detectado (inspeção × teste) | Gravidade | Esforço | Sugestão |
| :---: | --- | --- | :---: | :---: | --- |
| 1 | Ações de moderação (remover postagem, restringir membro) sem confirmação | Só inspeção | Alta | Leve | Modal de confirmação com o motivo e a opção de desfazer |
| 2 | Baixo contraste em campos, placeholders e botões secundários (FM11/AC4) | Só inspeção | Alta | Leve | Ajustar a paleta para no mínimo 4,5:1 (WCAG AA) |
| 3 | Postar/criar sem campos obrigatórios sinalizados e com envio vazio (AF9) | Só inspeção | Alta | Leve | Asterisco com legenda e botão desabilitado até preencher o mínimo |
| 4 | Texto perdido ao cancelar ou fechar o formulário, sem rascunho nem aviso (AF4/AF8) | Só inspeção | Alta | Moderado | Rascunho automático e confirmação antes de descartar |
| 5 | Comunidade sem configuração de visibilidade (pública/privada) (PS1) | Só inspeção | Alta | Moderado | Bloco "Privacidade" com Pública / Restrita / Privada e explicação |
| 6 | Comentário publicado não pode ser editado nem excluído (AF3) | Só inspeção | Alta | Moderado | Menu "Editar / Excluir" para o autor, com marca "(editado)" |
| 7 | Campos "Responder" e "Comentar" abertos ao mesmo tempo, com botões iguais (FM2) | Só inspeção | Alta | Moderado | Recolher o comentário enquanto a resposta estiver aberta |
| 8 | Feed sem busca, abas ou ordenação (NA2/FM4) | Só inspeção | Alta | Grande | Busca global e abas "Recentes / Populares" |
| 9 | Markdown cru (`**texto**`) no feed (AF1/CO2) | Só inspeção (*corrigido*: editor com formatação) | Alta | Leve | Manter o mesmo renderizador no feed e na comunidade |
| 10 | Consentimento LGPD sutil e automático no login (PS2) | Só inspeção (*corrigido*: termo obrigatório no cadastro, visto em S2) | Alta | Moderado | Manter o termo explícito e permitir revisá-lo no perfil |
| 11 | Categoria da comunidade em texto livre (AF11) | Só inspeção (*corrigido*: cartões de categoria, visto em S2) | Alta | Moderado | — |
| 12 | Sem painel de acessibilidade (contraste, fonte, animações) (AC5/AC6/AC8) | Só inspeção (*corrigido*: menu Acessibilidade, visto em S1) | Alta | Grande | Testar o painel com usuários do público-alvo |
| 13 | Exigências de "Participar" não comunicadas e ações que falham sem aviso (curtir sem participar, botões "mudos") (CO3/CO2) | **Ambos** (inspeção: CO3 "Participar não diz o que muda" e CO2 botões sem feedback; teste: E1, em S1 e S2) | Média | Leve | "Entre para participar" para visitante; ao curtir sem participar, aviso com atalho para "Participar"; confirmação de sucesso nas ações |
| 14 | Áreas que exigem conta (Encontros, Discussões públicas, Mapa) levam ao login sem aviso | Só teste (E2) | Média | Leve | Selo "Requer conta" no menu e, no login, dizer qual área foi pedida |
| 15 | Confirmação de senha falha várias vezes e a regra é vaga | Só teste (E4) | Média | Leve | Checklist de requisitos em tempo real e "mostrar senha" nos dois campos |
| 16 | Nome acessível dos links de Conteúdos muito longo | Só teste (E3) | Média | Leve | Usar só o título como nome do link e associar os metadados com `aria-describedby` |
| 17 | Ícones sem rótulo (curtir, comentar, denunciar) (AC1/CO3) | Só inspeção | Média | Leve | `aria-label` e tooltip em todos os ícones |
| 18 | Sem migalhas de pão nem destaque do item ativo (NA4) | Só inspeção | Média | Leve | Trilha "Início > Comunidades > Nome" |
| 19 | Denúncia sem confirmação e sem dizer se é anônima (CO2/PS) | Só inspeção | Média | Leve | Diálogo com motivo, aviso de anonimato e mensagem "Denúncia enviada" |
| 20 | Três formatos de data diferentes, um deles em inglês (FM6) | Só inspeção | Média | Leve | Uma única função de data em português |
| 21 | Sem Ajuda/FAQ no sistema (CO8) | Só inspeção (*corrigido*: "Ajuda e dúvidas" e guia condutor, vistos em S1 e S2) | Média | Moderado | — |
| 22 | Área de imagem opcional vazia ocupa a primeira dobra (banner da comunidade, capa do encontro) (PD4) | **Ambos** (inspeção: PD4 na comunidade; teste: E6 em criar encontro) | Baixa | Leve | Reduzir a área quando vazia ou levar o upload para o fim do formulário |
| 23 | "Link da reunião" do encontro on-line sem orientação e obrigatoriedade só revelada ao salvar | Só teste (E5) | Baixa | Leve | Asterisco desde o início e dica "Cole o link do Meet, Zoom ou Jitsi" |
| 24 | Cartão de encontro só abre pelo título | Só teste (E7) | Baixa | Leve | Cartão inteiro clicável e seta de expandir visível |

## Totais

| Indicador | Quantidade |
| --- | :---: |
| **Total geral de problemas distintos** | **24** |
| Detectados **só na inspeção** | **17** (5 deles já corrigidos na versão testada) |
| Detectados **só no teste de usabilidade** | **5** |
| Detectados **em ambas** | **2** |

```
Só inspeção  | █████████████████  17
Só teste     | █████               5
Ambas        | ██                  2
```

Os números serão atualizados quando as sessões S3 a S6 forem feitas.

## Considerações sobre as avaliações

**A importância de fazer as duas.** Os dois métodos encontraram coisas diferentes e se sobrepuseram pouco: só 2 de 24 problemas apareceram nos dois. A inspeção cobriu o sistema de forma ampla e sistemática. Ela achou problemas que um participante dificilmente notaria em uma sessão curta, como contraste insuficiente, dados de privacidade, ações irreversíveis de moderação e falta de ordenação quando houver muito conteúdo. O teste mostrou onde pessoas reais travaram: a confirmação de senha, curtir sem participar e o link do encontro on-line. Nenhum avaliador apontou esses três problemas lendo a lista de diretrizes.

**Os testes também confirmaram e validaram a inspeção.** O problema 13 (consequências de "Participar" não comunicadas) foi previsto na inspeção e depois apareceu em duas sessões diferentes. Por isso ele sobe na prioridade: deixou de ser hipótese e virou um bloqueio observado. Os testes também mostraram que cinco problemas da inspeção já tinham sido corrigidos entre agosto e novembro, o que serviu para conferir as correções feitas.

**Existe um método melhor que o outro?** Não. Eles respondem perguntas diferentes. A inspeção é mais barata, pode ser feita cedo e encontra mais problemas, mas parte deles é potencial e a gravidade é estimada por quem conhece o sistema. O teste empírico encontra menos problemas por sessão, mas todos foram vividos por um usuário, então a gravidade é mais confiável e aparecem dificuldades que nenhuma diretriz prevê. A melhor ordem é inspecionar primeiro, corrigir o óbvio e depois testar com usuários para descobrir o que a inspeção não alcança e confirmar o que ela previu. Para o público do TeVejo (pessoas com TEA, famílias e cuidadores), os testes ainda precisam incluir participantes desse público. Por isso as sessões pendentes devem recrutar ao menos um cuidador ou pessoa autista.

**Lições para as sessões pendentes.** Na sessão S2 o condutor guiou demais as tarefas, e o questionário de S2 ficou incompleto. Nas próximas: ler a tarefa sem dizer onde clicar, pedir que o participante pense em voz alta e aplicar o questionário completo no final.
