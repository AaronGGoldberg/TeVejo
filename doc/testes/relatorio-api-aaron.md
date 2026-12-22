# Testes de API — Aaron Guerra Goldberg

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN

**Aluno:** Aaron Guerra Goldberg · **Data da execução:** 14/11/2026

## O que eu testei

Usei os [casos de teste que eu tinha especificado](casos-de-teste.md) para testar duas funcionalidades da API:

- **CDU024 — Moderar conviventes.** Testei se o moderador consegue restringir ou banir um membro e se a API rejeita dados inválidos. Também conferi se um membro restrito fica impedido de postar e se um membro banido fica impedido de voltar à comunidade.
- **CDU025 — Analisar denúncias.** Testei a lista de denúncias pendentes e as decisões de aprovar ou reprovar. Conferi se a aprovação remove a postagem ou o comentário denunciado, se a reprovação mantém a postagem e se a API impede uma segunda decisão sobre a mesma denúncia.

## Execução e resultado

Os testes estão em [`test_api_aaron.py`](../../src/backend_django/comunidades/test_api_aaron.py). Rodei o comando abaixo a partir de `src/backend_django`, com as dependências instaladas:

```bash
python -B manage.py test comunidades.test_api_aaron --noinput -v 2
```

**Resultado: 17 testes passaram.** Usei um banco SQLite temporário. Os testes conferiram os códigos HTTP e, quando a ação alterava algum dado, verificaram também o que ficou salvo no banco.
