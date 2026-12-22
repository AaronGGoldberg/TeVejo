# Cobertura de Código do TeVejo

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN  
**Data da medição:** 14/11/2026  
**Ferramentas:** [coverage.py](https://coverage.readthedocs.io/) 7 (backend Django) e Vitest 4.1.5 com `@vitest/coverage-v8` (frontend Angular)  
**Relatório complementar:** [Cobertura de requisitos](cobertura-requisitos.md)

---

## 1. Resumo

| Camada | Testes | Resultado | Cobertura |
| :--- | :---: | :---: | :--- |
| Backend (Django REST) | 144 | 144 aprovados | **66%** (instruções + desvios); **75%** sem o script de seed `popular_banco.py` |
| Frontend (Angular) | 44 em 11 arquivos | 44 aprovados | **27,3%** das linhas de todos os `.ts` de `src/app`; **48,5%** só dos arquivos que algum teste carrega |

O número do backend usa `--branch`, então mistura linhas e desvios (`if`/`else`): 1361 de 1963 instruções (69,3%) e 169 de 370 desvios.

## 2. Backend - coverage.py

### 2.1. Comandos

A configuração está em [src/backend_django/.coveragerc](../../src/backend_django/.coveragerc) (mede desvios e ignora `venv`, migrações, `manage.py`, `asgi.py`, `wsgi.py` e os próprios arquivos de teste).

```bash
cd src/backend_django
pip install coverage
coverage run manage.py test
coverage report
coverage html   # relatório navegável em htmlcov/index.html
```

### 2.2. Por app

| App | Instruções | Não cobertas | Desvios | Desvios parciais | Cobertura |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `usuarios` | 421 | 12 | 78 | 7 | **95%** |
| `principal` + `config` (sem o seed) | 112 | 8 | 6 | 2 | **90%** |
| `conteudos` | 218 | 45 | 34 | 3 | **75%** |
| `comunidades` | 972 | 297 | 188 | 31 | **65%** |
| `principal/management/commands/popular_banco.py` (seed) | 240 | 240 | 64 | 0 | 0% |
| **Total** | **1963** | **602** | **370** | **43** | **66%** |

### 2.3. Por arquivo

```
Name                                              Stmts   Miss Branch BrPart  Cover   Missing
---------------------------------------------------------------------------------------------
comunidades\admin.py                                 40      0      0      0   100%
comunidades\apps.py                                   3      0      0      0   100%
comunidades\categorias.py                             1      0      0      0   100%
comunidades\models.py                               100      1      0      0    99%   164
comunidades\permissions.py                           12      6      4      0    38%   14-19
comunidades\serializers.py                          241     44     48      4    77%   45-46, 159-160, 163-179, 186-189, 228, 232-236, 239, 242-245, 249-251, 254-257, 284-287, 290-293, 313, 346, 351
comunidades\services.py                             230     71     98     22    62%   21, 32, 34, 42, 74->73, 93->92, 98-107, 111-118, 127, 129, 136, 138-143, 156-157, 180, 182, 188, 222->226, 224->226, 230-243, 251->exit, 259-264, 274-278, 286, 288, 297, 299, 305-306, 317-319, 323-330
comunidades\urls.py                                   4      0      0      0   100%
comunidades\views.py                                341    175     38      5    47%   38-40, 62-65, 77-79, 94-98, 107-108, 136-137, 150-160, 171-181, 194-200, 234-255, 268-269, 274, 283-293, 300-303, 306-322, 335-357, 372-373, 379, 382-383, 394-401, 406, 411-414, 425-426, 432-437, 442-450, 460-474, 492-497, 507-535, 545-549, 558, 567, 570
config\limites.py                                    19      0      0      0   100%
config\settings.py                                   42      1      4      2    93%   78->81, 106
config\urls.py                                        8      0      0      0   100%
conteudos\admin.py                                   10      0      0      0   100%
conteudos\apps.py                                     3      0      0      0   100%
conteudos\models.py                                  54      0     10      0   100%
conteudos\permissions.py                              8      4      2      0    40%   18-21
conteudos\serializers.py                             52      1      4      1    96%   94
conteudos\services.py                                30     15     10      2    42%   16, 20-23, 31-44, 55, 60
conteudos\urls.py                                     7      0      0      0   100%
conteudos\views.py                                   54     25      8      0    50%   37-39, 47-51, 56, 72-101
principal\admin.py                                    1      0      0      0   100%
principal\apps.py                                     3      0      0      0   100%
principal\management\commands\aguardar_banco.py      20      5      2      0    68%   28-32
principal\management\commands\popular_banco.py      240    240     64      0     0%   1-1445
principal\models.py                                   1      0      0      0   100%
principal\views.py                                   18      2      0      0    89%   23-24
usuarios\admin.py                                    39      0      0      0   100%
usuarios\apps.py                                      3      0      0      0   100%
usuarios\models.py                                   46      0     10      0   100%
usuarios\permissions.py                              13      2      4      2    76%   11, 22
usuarios\serializers.py                             177      5     38      3    95%   182, 264-265, 275-276
usuarios\services.py                                 54      1     18      2    96%   23->26, 105
usuarios\urls.py                                      4      0      0      0   100%
usuarios\views.py                                    85      4      8      0    94%   152-155
---------------------------------------------------------------------------------------------
TOTAL                                              1963    602    370     43    66%
```

### 2.4. O que está descoberto

| Arquivo | Linhas sem teste | Funcionalidade (CDU) |
| :--- | :--- | :--- |
| `comunidades/views.py` | 150-160, 171-181 | Participar e sair da comunidade (CDU-006) |
| `comunidades/views.py` | 283-293 | Publicar postagem (CDU-007) |
| `comunidades/views.py` | 234-255 | Criar encontro pela API (CDU-010) |
| `comunidades/views.py` | 300-322, 335-357 | Listar denúncias e aprovar/reprovar pela API (CDU-025) |
| `comunidades/views.py` | 394-414, 442-474 | Listar/publicar comentários, curtir e denunciar comentário (CDU-023) |
| `comunidades/views.py` | 507-535, 545-549 | Moderar convivente e histórico pela API (CDU-024) |
| `comunidades/services.py` | 98-118, 230-243, 323-330 | Regras de participação, reprovação de denúncia e remoção de curtida |
| `conteudos/views.py` | 37-56, 72-101 | Permissões do CRUD de conteúdo e denúncia pela API (CDU-011, CDU-022) |
| `conteudos/services.py` | 16-44 | Bloqueio de denúncia duplicada (CDU-022 FA I) |

Os modelos, serializers de usuário e o CDU-021 estão bem cobertos. O ponto fraco é a camada de **views** de `comunidades` (47%) e `conteudos` (50%): muitas regras são testadas direto no serializer ou no service, mas a rota HTTP nunca é chamada. As lacunas batem com os fluxos não implementados do [relatório de requisitos](cobertura-requisitos.md#5-análise) (CDU-006, 007, 023 e 025).

## 3. Frontend - Vitest + v8

### 3.1. Comandos

O provedor de cobertura não está no `package.json`; instale na mesma versão do Vitest antes de medir:

```bash
cd src/frontend-angular
npm install --no-save @vitest/coverage-v8@4.1.5
npx ng test --watch=false --coverage --coverage-include="src/app/**/*.ts" --coverage-exclude="**/*.spec.ts"
```

Sem `--coverage-include`, o v8 mede só os arquivos que algum teste importa, e as telas sem nenhum teste ficam de fora do total (por isso o número sobe para 48,5%). O valor de referência deste relatório é o de **todos os `.ts`**.

### 3.2. Totais (todos os `.ts` de `src/app`)

| Métrica | Cobertas / total | Cobertura |
| :--- | :---: | :---: |
| Instruções | 651 / 2322 | 28,0% |
| Desvios | 401 / 1116 | 35,9% |
| Funções | 139 / 624 | 22,3% |
| **Linhas** | **532 / 1952** | **27,3%** |

### 3.3. Por arquivo

| Arquivo | % Linhas | Situação |
| :--- | :---: | :--- |
| `pages/inicio/inicio.ts` | 100 | Testado (CDU-028) |
| `shared/texto-rico/texto-rico.ts` | 96,7 | Testado |
| `shared/hero-marca/hero-marca.ts` | 96,2 | Testado indiretamente |
| `shared/editor-texto/marcacao.ts` | 97,7 | Testado |
| `shared/marca.ts` | 94,1 | Testado indiretamente |
| `core/guia.service.ts` | 93,2 | Testado (CDU-026) |
| `core/auth.interceptor.ts` | 88,5 | Testado (CDU-001) |
| `core/role.guards.ts` | 84,2 | Testado (CDU-019) |
| `services/tags.service.ts` | 80,0 | Testado indiretamente |
| `pages/conteudo-educacional/conteudo-educacional.ts` | 73,3 | Só "should create" |
| `pages/cadastro/cadastro.ts` | 61,0 | Testado (CDU-002) |
| `shared/editor-texto/editor-texto.ts` | 58,3 | Indireto |
| `core/auth.service.ts` | 56,9 | Indireto |
| `app.ts` | 48,8 | Só criação do componente |
| `pages/perfil/perfil.ts` | 44,4 | Testado só a exclusão de conta (CDU-021) |
| `services/conteudo.service.ts` | 44,4 | Indireto |
| `pages/criar-comunidade/criar-comunidade.ts` | 25,0 | Só "should create" |
| `shared/guia/guia-tour.ts`, `botao-ajuda.ts`, `convite-guia.ts` | 2,8 a 19,3 | Sem teste próprio |
| `services/comunidade.service.ts` | 7,8 | Sem teste próprio |
| `shared/recortar-imagem/recortar-imagem.ts` | 3,6 | Sem teste |
| `pages/login`, `ajuda`, `comunidade-detalhe`, `criar-encontro`, `detalhe-conteudo`, `discussoes`, `encontros`, `explorar-comunidades`, `moderacao-comunidade`, `moderacao-picker`, `moderar-comunidade`, `postar-comunidade`, `postar-conteudo`, `termo-consentimento`; `core/comunidade.guards.ts`; `app.routes.ts`, `app.config.ts` | 0 | Sem teste |

## 4. Conclusão

- O **backend** está em um nível bom (66%, ou 75% sem o seed), puxado por `usuarios` (95%). Para subir, o caminho mais curto é testar as **views de `comunidades`** com `APITestCase`: participar, postar, comentar, reprovar denúncia e moderar. Isso também fecha os fluxos dos CDUs 006, 007, 023 e 025 no relatório de requisitos.
- O **frontend** está baixo (27,3%): 14 das 19 telas não têm teste. Os serviços `comunidade.service.ts` e `auth.service.ts` são usados por quase todas as telas, então testá-los dá o maior ganho por teste escrito.
- Para acompanhar a evolução, dá para incluir `coverage run`/`coverage report` no passo 4 do [backend-ci.yml](../../.github/workflows/backend-ci.yml) e `@vitest/coverage-v8` como `devDependency` no frontend.
