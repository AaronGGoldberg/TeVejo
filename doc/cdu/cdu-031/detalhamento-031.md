# CDU-031 — Denunciar Usuário

**Ator principal** — Convivente.

**Atores secundários** — Administrador do TeVejo (recebe e analisa a denúncia, CDU-032).

**Objetivo** — Avisar a equipe do TeVejo sobre uma **conta** (e não sobre uma única postagem): por exemplo, quem ofende, faz spam ou se passa por outra pessoa. A denúncia de postagem continua no CDU-022 e no CDU-025.

**Pré-condições** — O convivente está autenticado e aceitou a versão vigente do termo (CDU-019). A conta denunciada é de outra pessoa e está ativa.

**Pós-condição** — A denúncia fica registrada como **pendente**. Os administradores a veem na aba **Pessoas** e no perfil da conta. A pessoa denunciada não é avisada e não vê quem denunciou.

## Fluxo principal — pelo menu da postagem

| Etapa | Ação do convivente | Resposta do sistema |
| --- | --- | --- |
| 1 | Na comunidade, abre o menu **⋯** de uma postagem. | Mostra **Denunciar publicação** (CDU-022) e **Denunciar usuário**. A segunda opção não aparece para o próprio autor da postagem. |
| 2 | Seleciona **Denunciar usuário**. | Abre a janela **Denunciar pessoa**, com o nome da pessoa. |
| 3 | Escolhe o motivo (Ofensas ou assédio, Spam ou propaganda, Se passa por outra pessoa, Comportamento perigoso ou Outro motivo) e, se quiser, conta mais. | Valida que há um motivo. O complemento aceita até 500 letras. |
| 4 | Seleciona **Enviar denúncia**. | Registra a denúncia e exibe “Denúncia enviada. A equipe do TeVejo vai analisar. Obrigado por avisar.”. |

## Fluxo alternativo I — pelo perfil

Em `/pessoas/:id` (CDU-013), o convivente seleciona **Denunciar pessoa** e segue a partir da etapa 3. O botão não aparece para administradores.

## Fluxo de exceção — denúncia recusada

| Situação | Resposta |
| --- | --- |
| Nenhum motivo escolhido | “Escolha um motivo para denunciar.” |
| Já existe uma denúncia pendente do mesmo convivente contra a mesma pessoa | “Você já denunciou esta pessoa. A equipe do TeVejo vai analisar.” |
| Mais de 10 denúncias nas últimas 24 horas | “Você fez muitas denúncias hoje. Tente de novo amanhã.” |
| Tentou denunciar a si mesmo | “Você não pode denunciar a si mesmo.” |
| Conta inexistente ou inativa | HTTP 404 |

## Contrato da API

| Operação | Resposta |
| --- | --- |
| `POST /api/usuarios/perfis/7/denunciar/` com `motivo` (até 120 letras) e `detalhe` (opcional, até 500) | HTTP 201 com uma mensagem de confirmação. Só conviventes autenticados (HTTP 401 e 403 nos demais casos). |
