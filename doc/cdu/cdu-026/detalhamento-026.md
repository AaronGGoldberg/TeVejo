# CDU-026 — Guia Condutor

- **Autor**: Aaron Goldberg
- **Ator principal**: Convivente
- **Atores secundários**: Curador, moderador, administrador e visitante no tour manual
- **Resumo**: Esse caso de uso descreve o guia condutor do TeVejo: no primeiro acesso, o sistema convida o usuário a fazer um tour guiado pelo site. O guia, apresentado pelo personagem **Gui**, escurece a tela, destaca cada área com uma seta e explica para que ela serve, incluindo o passo a passo de como criar uma comunidade. O objetivo é que pessoas com pouca familiaridade com tecnologia (principalmente as mais velhas) consigam usar a plataforma com autonomia.
- **Pré-condição**: O convite automático exige autenticação, aceite do Termo de Consentimento (CDU019) e que o usuário ainda não tenha respondido. O tour manual pode ser aberto na Central de ajuda. As etapas disponíveis dependem das permissões da conta.
- **Pós-Condição**: O sistema registra que o usuário respondeu ao convite (aceitando ou recusando) e não volta a exibi-lo. O guia continua disponível a qualquer momento pelo botão de ajuda (CDU027).

## Fluxo Principal - Aceitar e concluir o guia
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 1 - O usuário entra no TeVejo pela primeira vez. | |
| | 2 - O sistema exibe o convite: "Quer que eu te mostre o site?", com as opções "Sim, me mostra!" e "Agora não". |
| 3 - O usuário escolhe "Sim, me mostra!". | |
| | 4 - O sistema registra a resposta ao convite e inicia o guia, escurecendo a tela e mostrando o balão de boas-vindas do Gui. |
| 5 - O usuário toca em "Próximo". | |
| | 6 - O sistema abre a tela correspondente, aguarda o alvo e mostra o balão com a etapa, o progresso e os controles de navegação. Se o alvo estiver indisponível, o texto aparece no centro. |
| 7 - O usuário avança até o último passo e toca em "Concluir". | |
| | 8 - O sistema encerra o guia e devolve a tela ao normal. |

## Fluxo Alternativo I - Recusar o convite
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 1.1 - No convite, o usuário escolhe "Agora não". | |
| | 1.2 - O sistema registra a resposta ao convite, fecha o convite e destaca o botão de ajuda no canto inferior direito com a mensagem: "Tudo bem! Quando quiser, é só tocar aqui." |

## Fluxo Alternativo II - Passo a passo de criação de comunidade (Convivente)
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 2.1 - Durante o guia, o convivente chega ao passo "Como criar uma comunidade". | |
| | 2.2 - O sistema abre a tela de criação de comunidade e destaca, em sequência: nome e descrição, escolha da categoria, ícone e banner (com recorte) e o botão "Criar comunidade", explicando que quem cria vira moderador(a). |
| | 2.3 - O sistema não cria nenhuma comunidade durante o guia; apenas demonstra os campos. |

## Fluxo Alternativo III - Guia para curador
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 3.1 - Um curador inicia o guia. | |
| | 3.2 - O sistema inclui etapas de publicação e edição de artigos e de criação, revisão e publicação de guias visuais para curadores. |

## Fluxo Alternativo IV - Sair do guia antes do fim
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 4.1 - O usuário toca em "Pular guia" ou pressiona a tecla Esc. | |
| | 4.2 - O sistema encerra o guia imediatamente, na tela que estiver aberta. |

## Fluxo Alternativo V - Refazer o guia
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 5.1 - O usuário toca no botão de ajuda e escolhe "Fazer o guia" (ou no botão "Fazer o guia" da Central de ajuda). | |
| | 5.2 - O sistema inicia o guia do primeiro passo, mesmo que o convite já tenha sido respondido. |

## Ordem do roteiro

| Etapa | Interações apresentadas |
| --- | --- |
| Comece por aqui | Controles do guia, menu e atalhos do Início. |
| Comunidades | Discussões públicas, busca, categorias, entrar e sair, ler publicações, curtir, comentar, responder, denunciar, abrir outros perfis e voltar a Minhas comunidades. |
| Conteúdos educacionais | Busca e filtros, referências, avisos de demonstração, salvar ou denunciar artigos, três caminhos visuais, busca de situações, cartões, progresso das rotinas e favoritos. |
| Encontros | Filtros, detalhes, confirmação e cancelamento de presença. |
| Mapa de serviços | Busca por endereço ou localização, filtros, Ver no mapa, Site e canais de contato disponibilizados pelo serviço ([CDU020](../cdu-020/detalhamento-020.md)). |
| Seu perfil | Editar dados, foto e biografia, sair da conta, listas privadas de salvos e encontros e opções de exclusão. |
| Criação e gestão | Criação de comunidade para conviventes, gestão e denúncias para moderadores, publicação e revisão para curadores e tela Pessoas para administradores. |
| Acessibilidade | Temas, tamanho do texto de 80% a 130%, contraste, espaçamento, redução de movimento, destaque de links, leitura em voz alta e VLibras. |
| Conheça o TeVejo e Ajuda | Sobre nós, contato com a equipe, perguntas frequentes e como refazer o tour. |
