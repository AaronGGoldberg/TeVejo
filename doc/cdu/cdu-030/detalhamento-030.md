# CDU-030 — Registrar Presença em Encontro

* **Ator principal**: Convivente
* **Atores secundários**: Moderador (acompanha a quantidade de presenças), OpenStreetMap (mostra o local no mapa).
* **Resumo**: O convivente avisa que vai participar de um encontro e vê no mapa onde ele acontece. O sistema conta quantas pessoas confirmaram presença, para que quem organiza possa se preparar. O convivente pode desmarcar a presença quando quiser.
* **Pré-condição**: Estar autenticado na plataforma como Convivente e existir um encontro futuro (ver CDU-005).
* **Pós-Condição**: A presença do convivente fica registrada (ou removida) e a contagem de presenças do encontro é atualizada.

## Fluxo Principal - Confirmar Presença

| Ações do ator | Ações do sistema |
| --- | --- |
| 1 - Abrir os detalhes de um encontro na área de "Encontros" |  |
|  | 2 - Exibir os detalhes do encontro, o local no mapa, o botão "Vou participar" e a quantidade de pessoas que já confirmaram |
| 3 - Clicar em "Vou participar" |  |
|  | 4 - Registrar a presença do convivente, atualizar a contagem e exibir: "Presença confirmada. Te esperamos lá!" O botão passa a mostrar "Não vou mais". |

## Fluxo Alternativo I - Cancelar Presença

| Ações do ator | Ações do sistema |
| --- | --- |
| 1.1 - Clicar em "Não vou mais" em um encontro em que já confirmou presença |  |
|  | 1.2 - Remover a presença, atualizar a contagem e exibir: "Tudo bem. Sua presença foi cancelada." |

## Fluxo Alternativo II - Encontro já aconteceu

| Ações do ator | Ações do sistema |
| --- | --- |
| 2.1 - Abrir os detalhes de um encontro que já passou |  |
|  | 2.2 - Exibir o encontro sem o botão de presença e com o aviso: "Este encontro já aconteceu." A contagem final continua visível. |

## Fluxo Alternativo III - Endereço não encontrado no mapa ou erro

| Ações do ator | Ações do sistema |
| --- | --- |
| 2.3 - Abrir os detalhes de um encontro cujo endereço o mapa não localiza, ou com o mapa indisponível |  |
|  | 2.4 - Exibir o endereço em texto no lugar do mapa, com a mensagem: "Não foi possível mostrar o mapa. O endereço está escrito acima." O botão de presença continua funcionando. |

## Diagrama de Interação (Sequência ou Comunicação)

> Substituir pela imagem correspondente...

## Diagrama de Classes de Projeto

> Substituir pela imagem contendo as classes (modelo, visão e templates) que implementam o respectivo CDU...
