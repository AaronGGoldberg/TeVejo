# Testes de API por Integrante

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN

**Atividade:** cada aluno entrega um conjunto de testes para os endpoints das funcionalidades em que fez a especificação dos casos de teste.

**Data do levantamento:** 04/12/2026

Este arquivo mostra, para cada integrante, os CDUs que ele especificou em [casos-de-teste.md](casos-de-teste.md) (seção 3, "Responsáveis pela escrita"), os endpoints dessas funcionalidades e os testes de API que existem hoje no repositório. A autoria vem do `git log` de cada arquivo.

## Resumo

| Integrante | CDUs especificados | Testes de API próprios | Relatório |
| :--- | :--- | :--- | :--- |
| Aaron Guerra Goldberg | 024, 025, 013 | ✅ [`comunidades/test_api_aaron.py`](../../src/backend_django/comunidades/test_api_aaron.py) (17) e [`usuarios/test_perfis.py`](../../src/backend_django/usuarios/test_perfis.py) | [relatorio-api-aaron.md](relatorio-api-aaron.md) |
| Ramon Couto Santos | 001, 002, 021 | ✅ `LoginTests` e `CadastroConviventeTests` em [`usuarios/test_api.py`](../../src/backend_django/usuarios/test_api.py), [`usuarios/test_excluir_conta.py`](../../src/backend_django/usuarios/test_excluir_conta.py) (25) | [relatorio-api-ramon.md](relatorio-api-ramon.md) |
| João Pedro Dantas Magalhães | 003, 011 | ⏳ Pendente | - |
| Fernando Yuri Vital de Aquino | 006, 007 | ⏳ Pendente | - |
| Lorrany Fagundes Campos da Silva | 008, 023 | ✅ [`comunidades/test_api_lorrany.py`](../../src/backend_django/comunidades/test_api_lorrany.py) (19) | [relatorio-api-lorrany.md](relatorio-api-lorrany.md) |
| Manoel Pinto | 010, 018 | ⏳ Pendente | - |

"Pendente" quer dizer que o integrante ainda não tem teste de API escrito por ele para esses CDUs. Os testes de modelo e serializer (`tests.py`, `test_comunidade.py`) não contam, porque não chamam os endpoints.

O Fernando Yuri também escreveu os testes de API dos guias visuais em [`guias/test_api.py`](../../src/backend_django/guias/test_api.py) (20 testes, CDU-033 e CDU-034), mas eles não são dos CDUs que ele especificou (006 e 007), por isso a linha dele continua pendente.

Para rodar os testes de API do backend, a partir de `src/backend_django`:

```bash
python -B manage.py test --noinput -v 2
```

---

## Aaron Guerra Goldberg - CDU024, CDU025 e CDU013

**Endpoints:**
- `POST /api/comunidades/<id>/moderar/` (restringir ou banir).
- `GET /api/comunidades/<id>/moderacao/` (denúncias pendentes).
- `POST /api/comunidades/<id>/moderacao/<denuncia>/<acao>/` (aprovar ou reprovar).
- `GET /api/usuarios/perfis/` e `GET /api/usuarios/perfis/<id>/` (consultar perfis).

**Testes:**
- `ModerarConviventesTests` (9 testes): restrição de 1 ou 2 dias, duração inválida, banimento com e sem justificativa, tipo e alvo inválidos, permissão só do moderador, membro restrito que não posta e membro banido que não volta.
- `AnalisarDenunciasTests` (8 testes): lista só as pendentes, aprovação remove a postagem ou o comentário, reprovação mantém a postagem, denúncia já decidida, id de outra comunidade, ação inválida e permissão só do moderador.
- `usuarios/test_perfis.py`: consulta de perfis do CDU013.

**Resultado:** 33 testes passaram em 29/11/2026: 17 de `test_api_aaron.py` e 16 de `test_perfis.py`.

**Situação:** ✅ Entregue, com relatório próprio em [relatorio-api-aaron.md](relatorio-api-aaron.md).

---

## Ramon Couto Santos - CDU001, CDU002 e CDU021

**Endpoints:**
- `POST /api/usuarios/login/`, `POST /api/token/refresh/` e `GET /api/usuarios/me/` (login e sessão).
- `POST /api/usuarios/cadastro/` (autocadastro).
- `POST /api/usuarios/me/excluir/` (excluir conta).

**Testes:**
- `LoginTests` (4 testes): login correto, senha incorreta, `me/` sem token e renovação do token.
- `CadastroConviventeTests` (7 testes): cadastro válido, papéis do usuário, senha fraca, e-mail repetido com outra caixa, nome curto, confirmação diferente e confirmação ausente.
- `ExcluirContaTests` (14 testes): fluxo principal, alternativos I e II e exceções I e II do CDU021.

**Resultado:** 25 testes passaram em 29/11/2026.

**Situação:** ✅ Entregue, com relatório próprio em [relatorio-api-ramon.md](relatorio-api-ramon.md).

---

## João Pedro Dantas Magalhães - CDU003 e CDU011

**Endpoints a testar:**
- `GET /api/conteudos/conteudo-educacional/` e `GET .../<id>/` (CDU003, listar e ver conteúdo).
- `POST`, `PUT`/`PATCH` e `DELETE /api/conteudos/conteudo-educacional/` (CDU011, gerenciar conteúdo, só curador).
- `GET` e `POST /api/conteudos/tags/` (tags do conteúdo).

**Testes que existem hoje:** só [`conteudos/tests.py`](../../src/backend_django/conteudos/tests.py), com testes de modelo e serializer. Nenhum teste chama a rota `conteudo-educacional`. Os 3 testes de `tags` em `conteudos/test_api.py` foram escritos por outro integrante.

**Sugestão de arquivo:** `conteudos/test_api_joao.py`, cobrindo os casos das seções 4.3 e 4.8 (quantidade de conteúdos, id inexistente, filtro por tag, limites de `titulo` 5-120, `fonte` 3-100, `corpo` 20-10000 e `tags` 1-5, e a permissão de curador).

**Situação:** ⏳ Pendente.

---

## Fernando Yuri Vital de Aquino - CDU006 e CDU007

**Endpoints a testar:**
- `POST /api/comunidades/<id>/participar/` e `POST /api/comunidades/<id>/sair/` (CDU006).
- `GET` e `POST /api/comunidades/<id>/postagens/` (CDU007).

**Testes que existem hoje:** ele tem testes de modelo e serializer em [`conteudos/tests.py`](../../src/backend_django/conteudos/tests.py) e [`usuarios/tests.py`](../../src/backend_django/usuarios/tests.py), e parte de [`comunidades/test_comunidade.py`](../../src/backend_django/comunidades/test_comunidade.py). A rota `participar` só aparece no teste de banimento do Aaron, e a rota `sair` não é testada. Os testes de `postagens` em `comunidades/test_api.py` são de outro integrante.

**Sugestão de arquivo:** `comunidades/test_api_fernando.py`, cobrindo os casos das seções 4.4 e 4.5 (entrar, entrar duas vezes, sair, visitante, `titulo` 1-50 e `conteudo` obrigatório).

**Situação:** ⏳ Pendente.

---

## Lorrany Fagundes Campos da Silva - CDU008 e CDU023

**Endpoints:**
- `POST /api/comunidades/criar/` (CDU008).
- `GET` e `POST /api/comunidades/<id>/postagens/<id>/comentarios/` e `POST .../postagens/<id>/curtir/` (CDU023).

**Testes:**
- `CriarComunidadeTests` (9 testes): nome com 3 caracteres (criador vira moderador e membro), limites do nome (80/81) e da descrição (500/501), nome vazio, nome repetido com outra caixa, categoria fora da lista, visitante e nome com 2 caracteres (falha esperada: o sistema ainda não exige o mínimo de 3).
- `ComentarPostagemTests` (7 testes): comentário de 1 caractere publicado e listado, limite de 1000/1001, vazio ou só espaços, não membro, visitante e postagem inexistente.
- `CurtirPostagemTests` (3 testes): curtir e descurtir, não membro e visitante.

**Resultado:** 19 testes executados em 03/12/2026: 18 passaram e 1 é falha esperada.

**Situação:** ✅ Entregue, com relatório próprio em [relatorio-api-lorrany.md](relatorio-api-lorrany.md).

---

## Manoel Pinto - CDU010 e CDU018

**Endpoints a testar:**
- `POST /api/comunidades/<id>/encontros/criar/` e `GET /api/comunidades/<id>/encontros/` (CDU010).
- `GET` e `PATCH /api/usuarios/me/` (CDU018).

**Testes que existem hoje:** ele tem commits de modelo e serializer em [`comunidades/tests.py`](../../src/backend_django/comunidades/tests.py) e [`usuarios/tests.py`](../../src/backend_django/usuarios/tests.py). Os testes de API `LocalDoEncontroTests` (`comunidades/test_api.py`) e `EditarPerfilTests` (`usuarios/test_api.py`) são de outro integrante.

**Sugestão de arquivo:** `comunidades/test_api_manoel.py` e `usuarios/test_api_manoel.py`, cobrindo os casos das seções 4.7 (limites de `titulo` e `endereco`, data no passado, só moderador cria) e do CDU018 (nome, e-mail, foto e biografia).

**Situação:** ⏳ Pendente.

---

## Como cada integrante pendente pode entregar

1. Criar uma branch `test/api-<nome>` a partir do `main`.
2. Criar o arquivo `test_api_<nome>.py` no app certo, reaproveitando a classe `ComunidadeApiBase` de `comunidades/test_api.py`.
3. Escrever um teste para cada caso especificado no documento de casos de teste, conferindo o código HTTP e o que ficou salvo no banco.
4. Rodar o próprio arquivo e a suíte inteira, por exemplo `python -B manage.py test comunidades.test_api_fernando --noinput -v 2`.
5. Escrever `doc/testes/relatorio-api-<nome>.md` no mesmo formato de [relatorio-api-aaron.md](relatorio-api-aaron.md) e abrir o PR.
6. Atualizar a linha do integrante na tabela de resumo deste arquivo.
