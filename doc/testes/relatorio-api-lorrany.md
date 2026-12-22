# Testes de API — Lorrany Fagundes Campos da Silva

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN

**Aluna:** Lorrany Fagundes Campos da Silva · **Data da execução:** 03/12/2026

## O que eu testei

Usei os [casos de teste que eu tinha especificado](casos-de-teste.md) (seções 4.6 e 4.10) para testar duas funcionalidades da API:

- **CDU008 — Criar Comunidade** (`POST /api/comunidades/criar/`). Testei a criação com nome de 3 caracteres e conferi a pós-condição do caso de uso: quem cria vira moderador e já entra como membro. Também testei os limites do nome (80 caracteres aceito, 81 recusado) e da descrição (500 aceito, 501 recusado). Testei ainda as recusas de nome vazio, nome repetido com outra caixa ("apoio tea" quando já existe "Apoio TEA"), categoria fora da lista e visitante sem login. Nos casos recusados, conferi que nenhuma comunidade foi salva.
- **CDU023 — Interação em Postagens**:
  - **Comentar** (`POST` e `GET /api/comunidades/<id>/postagens/<id>/comentarios/`). Testei um comentário de 1 caractere, que é publicado e aparece na lista da postagem. Testei o limite máximo (1000 caracteres, publicado sem cortes) e a recusa acima dele (1001). Também testei comentário vazio ou só com espaços, convivente que não é membro (HTTP 403), visitante sem login e postagem inexistente (HTTP 404).
  - **Curtir** (`POST /api/comunidades/<id>/postagens/<id>/curtir/`). Testei que o membro curte e, chamando de novo, descurte. Testei também que quem não é membro e o visitante sem login não conseguem curtir.

## Onde estão os testes

Todos ficam em [`comunidades/test_api_lorrany.py`](../../src/backend_django/comunidades/test_api_lorrany.py):

| CDU | Classe | Testes |
| :--- | :--- | :---: |
| CDU008 | `CriarComunidadeTests` | 9 |
| CDU023 (comentar) | `ComentarPostagemTests` | 7 |
| CDU023 (curtir) | `CurtirPostagemTests` | 3 |
| **Total** | | **19** |

Os testes usam a mesma base dos outros testes de comunidade (`ComunidadeApiBase`, em `comunidades/test_api.py`). Essa base cria um moderador, dois membros, a comunidade "Apoio TEA" e uma postagem.

## Execução e resultado

Rodei o comando abaixo a partir de `src/backend_django`, com as dependências instaladas:

```bash
python -B manage.py test comunidades.test_api_lorrany --noinput -v 2
```

**Resultado: 19 testes executados, 18 passaram e 1 é falha esperada** (`Ran 19 tests ... OK (expected failures=1)`). Os testes rodaram num banco SQLite temporário. Eles conferiram os códigos HTTP e, quando a ação alterava algum dado, verificaram também o que ficou salvo no banco.

## Diferenças entre a especificação e o sistema

Ao transformar os casos de teste em testes automatizados, encontrei três pontos em que o sistema não segue o que está especificado:

| CDU | Especificação | Sistema hoje | O que eu fiz |
| :--- | :--- | :--- | :--- |
| CDU008 | Nome com **no mínimo 3** caracteres ("AB" deve ser recusado) | Não há tamanho mínimo: "AB" é aceito | Escrevi o teste conforme a especificação e marquei como **falha esperada** (`@expectedFailure`). Ele passa a valer quando a regra for implementada. **É um defeito encontrado.** |
| CDU008 | Nome com **no máximo 50** caracteres | O limite é **80** (`config/limites.py`) | Testei o limite real (80/81) |
| CDU023 | Comentário com **no máximo 280** caracteres | O limite é **1000** (`config/limites.py`) | Testei o limite real (1000/1001) |

Os limites de 80 e 1000 foram definidos pela equipe depois da especificação e são os mesmos do frontend (`shared/limites.ts`). Por isso, o certo é atualizar as seções 4.6 e 4.10 do documento de casos de teste com os valores novos. O mínimo de 3 caracteres do nome continua sendo uma regra que falta no sistema.

A mensagem de erro também mudou. Para quem não é membro, a especificação prevê "Apenas membros podem comentar nesta postagem.", mas a API devolve "Você precisa participar da comunidade para interagir com a postagem.". O comportamento (bloquear com HTTP 403) é o esperado.

## Casos especificados que ainda não estão automatizados

- **CDU008:** o redirecionamento para a tela de login depois da criação e o redirecionamento do visitante. São comportamentos do frontend: a API só recusa o pedido sem login, e isso está testado.
- **CDU023:** a renderização do comentário "sem cortes" na tela, que também é do frontend. Na API, conferi que o texto salvo é idêntico ao enviado.
