# Testes de API — Ramon Couto Santos

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN

**Aluno:** Ramon Couto Santos · **Data da execução:** 29/11/2026

## O que eu testei

Usei os [casos de teste que eu tinha especificado](casos-de-teste.md) (seções 4.1, 4.2 e 4.14) para testar três funcionalidades da API:

- **CDU001 — Fazer Login** (`POST /api/usuarios/login/`, `POST /api/token/refresh/`, `GET /api/usuarios/me/`). Testei o login com e-mail e senha corretos, que devolve `access` e `refresh`, e o login com senha incorreta, que a API recusa com HTTP 400. Também conferi que a rota `me/` exige token (HTTP 401 sem ele) e que o `refresh` gera um novo `access`.
- **CDU002 — Autocadastro** (`POST /api/usuarios/cadastro/`). Testei o cadastro válido, que cria um Convivente, devolve os tokens, não expõe a senha e marca o termo de consentimento como pendente. Também testei as recusas: senha fraca, e-mail já usado com outra caixa, nome com menos de 3 caracteres, confirmação de senha diferente e confirmação ausente. Nos casos recusados, conferi que nada foi salvo no banco.
- **CDU021 — Excluir Conta e Dados Pessoais** (`POST /api/usuarios/me/excluir/`). Testei os fluxos do caso de uso:
  - **Principal:** a conta e as postagens são apagadas, o token deixa de valer, o mesmo e-mail pode ser cadastrado de novo e a conta do Google confirma digitando "excluir".
  - **Alternativo I:** as postagens e os comentários são mantidos com o autor "Usuário removido", inativo e sem senha. A conta anônima não pode ser excluída de novo.
  - **Alternativo II:** a comunidade criada pelo usuário é excluída por completo e não passa para o administrador. Os conteúdos do curador passam para outro curador, e o único curador com conteúdos é bloqueado (HTTP 409).
  - **Exceção I:** com senha incorreta ou ausente, ou para um visitante, nada é excluído.
  - **Exceção II:** uma falha simulada no meio da exclusão devolve HTTP 500 e desfaz tudo.

## Onde estão os testes

| CDU | Arquivo | Classe | Testes |
| :--- | :--- | :--- | :---: |
| CDU001 | [`usuarios/test_api.py`](../../src/backend_django/usuarios/test_api.py) | `LoginTests` | 4 |
| CDU002 | [`usuarios/test_api.py`](../../src/backend_django/usuarios/test_api.py) | `CadastroConviventeTests` | 7 |
| CDU021 | [`usuarios/test_excluir_conta.py`](../../src/backend_django/usuarios/test_excluir_conta.py) | `ExcluirContaTests` | 14 |
| **Total** | | | **25** |

O arquivo `usuarios/test_api.py` também tem testes de outros CDUs (018, 019 e 026). Os meus são só as duas classes da tabela.

## Execução e resultado

Rodei o comando abaixo a partir de `src/backend_django`, com as dependências instaladas:

```bash
python -B manage.py test usuarios.test_api.LoginTests usuarios.test_api.CadastroConviventeTests usuarios.test_excluir_conta --noinput -v 2
```

**Resultado: 25 testes passaram** (`Ran 25 tests ... OK`). Usei um banco SQLite temporário. Os testes conferiram os códigos HTTP e, quando a ação alterava algum dado, verificaram também o que ficou salvo no banco.

## Casos especificados que ainda não estão automatizados

Os casos abaixo foram executados à mão em 22/10/2026 e estão como "Aprovado" no documento de casos de teste, mas ainda não têm teste automatizado:

- **CDU001:** login por username, e-mail em maiúsculas, usuário inexistente, conta inativa, identificador vazio ou ausente, senha vazia, refresh inválido e espaços nas bordas.
- **CDU002:** username já cadastrado ou com espaço, e-mail sem @, todos os campos ausentes e os limites de 80/81 caracteres do nome, 150/151 do username e 7/8 da senha.
