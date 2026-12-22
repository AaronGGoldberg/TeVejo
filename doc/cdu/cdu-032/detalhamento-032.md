# CDU-032 — Sancionar Usuário e Consultar o Log

**Ator principal** — Administrador do TeVejo (conta `is_staff`).

**Atores secundários** — Convivente sancionado (vê o motivo ao tentar entrar).

**Objetivo** — Banir ou restringir, no site inteiro, uma conta indesejada ou denunciada (CDU-031), deixando registrado o motivo, quem aplicou e quando.

**Pré-condições** — O administrador está autenticado. A conta é de um convivente ou curador e **não** é de administrador (administradores não são sancionados por esta tela, nem a própria conta).

**Pós-condição** — A sanção fica no log (histórico). O log nunca é apagado: uma sanção revogada continua registrada.

## Tipos de sanção

| Tipo | Efeito |
| --- | --- |
| **Restringir** (de 1 a 365 dias) | A pessoa entra e lê normalmente, mas **não** publica, comenta, cria comunidade nem cria encontro até a restrição terminar. Vale em todo o site (a restrição por comunidade do CDU-024 continua separada). |
| **Banir** | A conta é bloqueada: a pessoa não consegue entrar, e as sessões abertas são derrubadas. Vale até um administrador revogar. |

## Fluxo principal

| Etapa | Ação do administrador | Resposta do sistema |
| --- | --- | --- |
| 1 | Abre **Pessoas** e escolhe uma conta (as denunciadas aparecem primeiro). | Abre o perfil com a área **Administração da conta**: situação (ativa, restrita ou banida), histórico de sanções e denúncias recebidas, com o motivo, o autor e a data de cada uma. |
| 2 | Em **Aplicar uma sanção**, escolhe **Restringir** (e os dias) ou **Banir**, e escreve o motivo (de 5 a 500 letras). | Valida os campos. |
| 3 | Seleciona **Restringir** ou **Banir**. | Restringir aplica na hora. **Banir pede uma confirmação** (“Banir impede a pessoa de entrar até alguém revogar. Tem certeza?”). |
| 4 | Confirma. | Registra a sanção no log, marca as denúncias pendentes contra a conta como **analisadas** e atualiza a tela. |

## Fluxo alternativo I — Revogar

Com uma sanção em vigor, o administrador informa, se quiser, o motivo da revogação e seleciona **Revogar banimento** (ou **restrição**). A sanção passa a constar como **Revogada**, com quem revogou e quando. Se era um banimento, a conta volta a poder entrar.

## Fluxo alternativo II — O que a pessoa sancionada vê

- **Banida:** ao tentar entrar com a senha **correta**, vê “Sua conta está suspensa. Motivo: … Se você acha que houve um engano, fale com a equipe do TeVejo.”. Com a senha errada, vê a mensagem comum, para não revelar nada sobre a conta a quem não a conhece.
- **Restrita:** entra normalmente. Ao tentar publicar, vê “Sua conta está restrita até dd/mm/aaaa. Motivo: …”.

## Fluxo de exceção

| Situação | Resposta |
| --- | --- |
| Motivo vazio ou com menos de 5 letras | “Explique o motivo, com 5 a 500 letras.” |
| Restrição sem os dias, ou com mais de 365 | “Informe por quantos dias (de 1 a 365).” |
| Conta já banida, ou já restrita | A sanção repetida é recusada. É preciso revogar antes. |
| Conta de administrador, ou a própria | Recusado. |
| Sanção já terminada ou já revogada | Não pode ser revogada de novo. |
| Quem não é administrador | HTTP 403 (HTTP 401 sem login). |

## Contrato da API

| Operação | Resposta |
| --- | --- |
| `GET /api/usuarios/perfis/7/` (como administrador) | Inclui `administracao`: `situacao`, `sancao_ativa_id`, `sancoes` (log) e `denuncias`. |
| `POST /api/usuarios/perfis/7/sancoes/` com `tipo` (`restringir` ou `banir`), `motivo` e, na restrição, `duracao_dias` | HTTP 201 com a `administracao` atualizada. |
| `POST /api/usuarios/sancoes/4/revogar/` com `motivo` (opcional) | HTTP 200 com a `administracao` atualizada. |

## Privacidade (LGPD)

O log guarda o motivo, o administrador responsável e as datas, e só é visto por administradores. O motivo é mostrado à própria pessoa sancionada. Se a conta for excluída pelo CDU-021, o histórico dela é removido junto.
