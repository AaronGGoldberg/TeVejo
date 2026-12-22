# CDU-013 — Ver Perfil de Outros Usuários

**Atores** — Convivente (abre o perfil pelo nome de quem postou) e Administrador do TeVejo (também lista e busca pessoas). Administrador é a conta com `is_staff`, a mesma que entra no painel de administração.

**Objetivo** — Conhecer outro participante do TeVejo: nome, biografia, foto, as comunidades de que ele participa e as últimas postagens. Para o administrador, o perfil é também o ponto de partida para analisar uma conta denunciada (CDU-032).

**Pré-condições** — A pessoa está autenticada. O convivente também aceitou a versão vigente do termo (CDU-019). O perfil escolhido pertence a outro convivente ou curador. Contas banidas só aparecem para administradores.

**Pós-condição** — Os dados de apresentação da pessoa são exibidos em modo de leitura.

## Fluxo principal — Convivente

| Etapa | Ação do convivente | Resposta do sistema |
| --- | --- | --- |
| 1 | Abre uma comunidade e seleciona o **nome** de quem escreveu uma postagem ou um comentário. | Abre o perfil em `/pessoas/:id`. O nome de quem não é convivente, ou o seu próprio, não vira link (o próprio perfil fica em **Meu perfil**, CDU-018). |
| 2 | Lê o perfil. | Mostra nome, foto (ou iniciais), biografia, **Comunidades** de que a pessoa participa ou que modera (com link para cada uma) e as **5 últimas postagens**, com a comunidade, a data e as contagens de curtidas e comentários. |
| 3 | Seleciona **Voltar**. | Retorna à tela de origem. |
| 4 | Opcionalmente, seleciona **Denunciar pessoa**. | Abre o CDU-031. |

Quando faltam dados, a interface exibe as iniciais, “Biografia não informada.”, “Ainda não participa de nenhuma comunidade.” ou “Ainda não fez nenhuma postagem.”.

## Fluxo principal — Administrador

| Etapa | Ação do administrador | Resposta do sistema |
| --- | --- | --- |
| 1 | Abre **Pessoas** no menu. O item só existe para administradores. | Lista até 20 perfis por página. Quem tem **denúncia pendente** vem primeiro, com a quantidade; contas restritas ou banidas têm um selo. |
| 2 | Opcionalmente, busca pelo nome ou aciona **Só denunciadas**. | Filtra a lista e volta à primeira página. |
| 3 | Seleciona o nome de uma pessoa. | Abre o perfil com a área **Administração da conta** (situação, histórico de sanções e denúncias recebidas), descrita no CDU-032. |
| 4 | Seleciona **Voltar para pessoas**. | Retorna à busca e à página de origem. |

A lista omite o próprio administrador e as contas exclusivamente administrativas. Contas banidas continuam na lista do administrador, para que o histórico possa ser consultado e a sanção revogada.

## Fluxo alternativo I — Perfil inexistente ou indisponível

Endereço inválido, ou pessoa com perfil desativado, banido (para quem não é administrador) ou excluído. O sistema exibe **“Perfil não encontrado.”**. A API retorna o mesmo HTTP 404 para um perfil inexistente ou fora do conjunto consultável.

## Fluxo alternativo II — Erro ao carregar o perfil

A conexão falha, o servidor informa um erro ou a resposta chega incompleta. O sistema exibe **“Não foi possível carregar o perfil. Tente novamente mais tarde.”** com a opção **Tentar novamente**.

## Fluxo de exceção — Acesso à lista sem ser administrador

O convivente que digita o endereço `/pessoas` é levado ao início. A API devolve HTTP 403.

## Contrato da API

| Operação | Quem pode | Resposta |
| --- | --- | --- |
| `GET /api/usuarios/perfis/?search=Ana&page=1&denunciadas=1` | Administrador | Lista paginada (`count`, `next`, `previous`, `results`). Cada item tem `id`, `nome`, `biografia`, `foto`, `situacao` (`ativa`, `restrita` ou `banida`) e `denuncias_pendentes`. Os parâmetros são opcionais. |
| `GET /api/usuarios/perfis/7/` | Convivente (com o termo aceito) ou administrador | `id`, `nome`, `biografia`, `foto` (caminho relativo), `comunidades` e `postagens`. Para o administrador, também `administracao`. |

Uma visita sem autenticação recebe HTTP 401. Quem não tem o papel exigido recebe HTTP 403. O e-mail e outros dados pessoais **não** são expostos. A edição dos dados pessoais continua no CDU-018.

## Privacidade (LGPD)

Mostrar as comunidades de uma pessoa revela onde ela participa, o que pode dizer algo sobre a saúde dela. Por isso o perfil só abre para conviventes logados, nunca para visitantes, e a lista de pessoas é restrita à equipe. Uma opção para a pessoa ocultar as próprias comunidades é uma melhoria futura.
