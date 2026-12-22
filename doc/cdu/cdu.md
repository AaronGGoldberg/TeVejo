# Modelo de Casos de Uso

## Histórico de Revisões

| Data | Versão | Descrição | Autores |
| :--: | :----: | :-------: | :-----: |
| 23/10/2025 | 1.0 | Versão inicial |  Lorrany Fagundes |
| 05/02/2026 | 1.1 | Versão Atualizada |  Fernando Yuri |
| 19/10/2026 | 1.2 | Inclusão do CDU-026 (Guia Condutor) e do CDU-027 (Consultar Ajuda e FAQ) |  Aaron Goldberg |
| 22/10/2026 | 1.3 | Inclusão do CDU-028 (Visualizar Página Inicial) e confirmação de senha no CDU-002 |  Ramon Couto |
| 14/11/2026 | 1.4 | Inclusão do CDU-021 (Excluir Conta e Dados Pessoais) |  Ramon Couto |
| 15/11/2026 | 1.5 | Inclusão do CDU-029 (Ajustar Acessibilidade) | Aaron Goldberg |
| 25/11/2026 | 1.6 | Inclusão do CDU-030 (Registrar Presença em Encontro, antes listado como CDU-009) e atualização do CDU-009 para usar o OpenStreetMap | Ramon Couto |
| 26/11/2026 | 1.7 | CDU-009 e CDU-030 marcados como implementados e ✅ na listagem de todos os casos implementados | Ramon Couto |
| 26/11/2026 | 1.8 | Implementação da busca de pessoas e consulta de perfis no CDU-013 | Aaron Goldberg |
| 26/11/2026 | 1.9 | CDU-013: o perfil mostra comunidades e últimas postagens, abre pelo nome do autor e a lista de pessoas passa a ser só dos administradores. Inclusão do CDU-031 (Denunciar Usuário) e do CDU-032 (Sancionar Usuário e Consultar o Log) | Ramon Couto |
| 26/11/2026 | 1.10 | Inclusão do CDU-033 (Consultar Guias e Rotinas Visuais) e do CDU-034 (Manter Guia Visual), da aba "Guias e Rotinas Visuais" em Conteúdos Educacionais (issue #343) | Fernando Yuri |
| 03/12/2026 | 1.11 | Inclusão do CDU-035 (Consultar Sobre Nós) | Aaron Goldberg |
| 04/12/2026 | 1.12 | Listagem única em ordem numérica e títulos dos detalhamentos padronizados | Ramon Couto |

## 1. Diagrama de Casos de Uso

![Diagrama de casos de uso do TeVejo](diagrama-casos-de-uso.png)

## 2. Casos de Uso e Situação da Implementação

Legenda: ✅ Implementado · 🟡 Parcial · ❌ Não implementado. Situação conferida no código em 26/11/2026 (API Django REST em `src/backend_django` e frontend Angular em `src/frontend-angular`).

| CDU | Caso de uso | Situação | Onde está / o que falta |
| :-- | :-- | :--: | :-- |
| [CDU-001](cdu-001/detalhamento-001.md) | Fazer Login | ✅ | `POST /api/usuarios/login/` (e-mail ou username, e login com Google) e tela `/login` |
| [CDU-002](cdu-002/detalhamento-002.md) | Autocadastro | ✅ | `POST /api/usuarios/cadastro/` com confirmação de senha e tela `/cadastro` |
| [CDU-003](cdu-003/detalhamento-003.md) | Visualizar Conteúdo Educacional | ✅ | `GET /api/conteudos/conteudo-educacional/` e telas `/conteudo-educacional` e `/conteudo-educacional/:id` |
| [CDU-004](cdu-004/detalhamento-004.md) | Visualizar Discussões Públicas | ✅ | Tela `/discussoes`, que reúne as postagens das comunidades |
| [CDU-005](cdu-005/detalhamento-005.md) | Visualizar Encontros Públicos | ✅ | `GET /api/comunidades/encontros/` (filtro "minhas comunidades") e tela `/encontros` |
| [CDU-006](cdu-006/detalhamento-006.md) | Participar de Comunidade | ✅ | `POST /api/comunidades/<id>/participar/` e `/sair/` |
| [CDU-007](cdu-007/detalhamento-007.md) | Postar em Comunidade | ✅ | `POST /api/comunidades/<id>/postagens/` e tela `/comunidades/:id/postar` |
| [CDU-008](cdu-008/detalhamento-008.md) | Criar Comunidade | ✅ | `POST /api/comunidades/criar/` e tela `/criar-comunidade` |
| [CDU-009](cdu-009/detalhamento-009.md) | Visualizar Mapa de Serviços de Saúde | ✅ | Tela `/mapa-servicos` com mapa do OpenStreetMap (Leaflet), serviços de saúde próximos (Overpass), lista por distância e busca de bairro. Os filtros por especialidade foram retirados: o OpenStreetMap quase não classifica as clínicas por especialidade |
| [CDU-010](cdu-010/detalhamento-010.md) | Criar Encontro | ✅ | `POST /api/comunidades/<id>/encontros/criar/` e tela `/comunidades/:id/encontros/criar` |
| [CDU-011](cdu-011/detalhamento-011.md) | Gerenciar Conteúdo Educacional | ✅ | CRUD em `/api/conteudos/conteudo-educacional/` (somente curador) e tela `/postar-conteudo` |
| [CDU-012](cdu-012/detalhamento-012.md) | Gerenciar Comunidades | ✅ | `PATCH`/`DELETE /api/comunidades/<id>/` (moderador) e tela `/comunidades/:id/editar` |
| [CDU-013](cdu-013/detalhamento-013.md) | Ver Perfil de Outros Usuários | ✅ | Perfil em `/pessoas/:id` (aberto pelo nome do autor nas postagens e comentários), com comunidades e últimas postagens; lista e busca em `/pessoas` só para administradores, pela API `/api/usuarios/perfis/` |
| [CDU-014](cdu-014/detalhamento-014.md) | Gerenciar Administradores | 🟡 | Possível só pelo Django Admin (`/admin/`, `is_staff`/`is_superuser`); falta a regra de hierarquia do Fluxo Alternativo I |
| [CDU-015](cdu-015/detalhamento-015.md) | Gerenciar Moderadores | 🟡 | O moderador é o criador da comunidade e pode ser trocado no Django Admin; falta a tela de listar/adicionar/remover moderadores |
| [CDU-016](cdu-016/detalhamento-016.md) | Gerenciar Curadores | ✅ | Pelo Django Admin (`CuradorAdmin`): adicionar, editar e remover curadores |
| [CDU-017](cdu-017/detalhamento-017.md) | Gerenciar Conviventes | ✅ | Pelo Django Admin (`ConviventeAdmin`): visualizar, ativar/desativar e excluir |
| [CDU-018](cdu-018/detalhamento-018.md) | Editar Dados Pessoais | ✅ | `PATCH /api/usuarios/me/` (nome, e-mail, biografia, foto) e tela `/perfil` |
| [CDU-019](cdu-019/detalhamento-019.md) | Exibir Termo de Consentimento e Responsabilidade | ✅ | `POST /api/usuarios/me/aceitar-termo/`, versão do termo e tela `/termo-consentimento` |
| [CDU-020](cdu-020/detalhamento-020.md) | Sugestão de Encaminhamento | ✅ | Contato com serviços no mapa e filtro por especialidade |
| [CDU-021](cdu-021/detalhamento-021.md) | Excluir Conta e Dados Pessoais | ✅ | `POST /api/usuarios/me/excluir/` e "Zona de perigo" da tela `/perfil` |
| [CDU-022](cdu-022/detalhamento-022.md) | Denunciar Conteúdo Educacional | ✅ | `POST /api/conteudos/conteudo-educacional/<id>/denunciar/` e modal na tela do conteúdo |
| [CDU-023](cdu-023/detalhamento-023.md) | Interação em Postagens | ✅ | Curtir, comentar e denunciar postagens e comentários (`/api/comunidades/<id>/postagens/<id>/...`) |
| [CDU-024](cdu-024/detalhamento-024.md) | Moderar Conviventes | ✅ | `POST /api/comunidades/<id>/moderar/` (restringir e banir) e tela `/comunidades/:id/moderar` |
| [CDU-025](cdu-025/detalhamento-025.md) | Analisar Denúncias | ✅ | `/api/comunidades/<id>/moderacao/` (aprovar/reprovar) e tela `/moderacao` |
| [CDU-026](cdu-026/detalhamento-026.md) | Guia Condutor | ✅ | `POST /api/usuarios/me/guia/` e componente de tour guiado |
| [CDU-027](cdu-027/detalhamento-027.md) | Consultar Ajuda e Perguntas Frequentes | ✅ | Tela `/ajuda` com busca nas perguntas |
| [CDU-028](cdu-028/detalhamento-028.md) | Visualizar Página Inicial | ✅ | Tela inicial `/` para visitante, convivente e curador |
| [CDU-029](cdu-029/detalhamento-029.md) | Ajustar Acessibilidade | ✅ | Tela `/acessibilidade` (tamanho de letra, contraste, leitura em voz alta) e tradutor de Libras (VLibras) |
| [CDU-030](cdu-030/detalhamento-030.md) | Registrar Presença em Encontro | ✅ | Antes listado como CDU-009. `POST`/`DELETE /api/comunidades/encontros/<id>/presenca/`, botão "Vou participar", contagem e mapa do local em `/encontros` |
| [CDU-031](cdu-031/detalhamento-031.md) | Denunciar Usuário | ✅ | `POST /api/usuarios/perfis/<id>/denunciar/`; botão **Denunciar pessoa** no perfil e opção **Denunciar usuário** no menu ⋯ da postagem |
| [CDU-032](cdu-032/detalhamento-032.md) | Sancionar Usuário e Consultar o Log | ✅ | Restringir ou banir no site inteiro, revogar e histórico (log) no perfil, só para administradores (`is_staff`): `POST /api/usuarios/perfis/<id>/sancoes/` e `POST /api/usuarios/sancoes/<id>/revogar/` |
| [CDU-033](cdu-033/detalhamento-033.md) | Consultar Guias e Rotinas Visuais | ✅ | Aba "Guias e Rotinas Visuais" em `/conteudo-educacional?aba=guias` (três caminhos e busca do "Aconteceu agora"), detalhe em `/guias/:id`; `GET /api/guias/`, favoritos (`/api/guias/<id>/favorito/`) e progresso de rotina (`/api/guias/<id>/progresso/`) na conta ou no navegador |
| [CDU-034](cdu-034/detalhamento-034.md) | Manter Guia Visual | ✅ | Editor do curador em `/guias/novo` e `/guias/:id/editar`; `POST`/`PATCH`/`DELETE /api/guias/` e `POST /api/guias/<id>/publicar/` e `/despublicar/`, com as regras de publicação |
| [CDU-035](cdu-035/detalhamento-035.md) | Consultar Sobre Nós | ✅ | Página pública `/sobre-nos`, com atalho abaixo de Discussões públicas |

**Resumo:** 35 casos de uso listados, todos com detalhamento — 33 implementados (✅) e 2 parciais (🟡).
