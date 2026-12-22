# Testes do TeVejo

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN  
**Última atualização:** 04/12/2026

Esta pasta reúne tudo o que se refere a testes e qualidade: o planejamento (casos de teste), os relatórios de cada atividade, o inventário dos testes automatizados e as evidências de execução.

## 1. Situação geral

| Atividade | Situação | Documento |
| :--- | :---: | :--- |
| Casos de teste (classes de equivalência e valor limite) | ✅ | [casos-de-teste.md](casos-de-teste.md) |
| Cobertura de requisitos e de código | ✅ | [cobertura-requisitos.md](cobertura-requisitos.md) · [cobertura-codigo.md](cobertura-codigo.md) |
| Testes de API por integrante | 🟡 3 de 6 entregues | [testes-api-equipe.md](testes-api-equipe.md) |
| Ferramentas de teste (SonarQube, Playwright e Locust) | ✅ | [relatorio-ferramentas-teste.md](relatorio-ferramentas-teste.md) |
| Inspeção de usabilidade (Lista EURECA) | ✅ | [inspecao-eureca.md](inspecao-eureca.md) |
| Avaliação empírica de usabilidade | 🟡 2 de 6 sessões | [avaliacao-empirica-consolidada.md](avaliacao-empirica-consolidada.md) |

Legenda: ✅ concluído · 🟡 parcial.

## 2. Documentos

### 2.1 Planejamento e cobertura

- [Casos de teste dos CDUs](casos-de-teste.md) — classes de equivalência e análise de valor limite por CDU, com o responsável por cada um.
- [Cobertura de requisitos](cobertura-requisitos.md) (14/11/2026) — fluxos dos CDUs planejados, implementados, executados e bem-sucedidos.
- [Cobertura de código](cobertura-codigo.md) (14/11/2026) — coverage.py no backend e Vitest + v8 no frontend.
- [Cobertura do CDU-003 e do CDU-011](cobertura-cdu003-cdu011-joao.md) (01/11/2026) — relatório individual do João Pedro.

### 2.2 Testes de API por integrante

Cada integrante testa os endpoints dos CDUs cujos casos de teste especificou. A situação de todos está em [testes-api-equipe.md](testes-api-equipe.md).

| Integrante | CDUs | Arquivo de teste | Relatório |
| :--- | :--- | :--- | :--- |
| Aaron Guerra Goldberg | 024, 025 e 013 | [`comunidades/test_api_aaron.py`](../../src/backend_django/comunidades/test_api_aaron.py), [`usuarios/test_perfis.py`](../../src/backend_django/usuarios/test_perfis.py) | [relatorio-api-aaron.md](relatorio-api-aaron.md) (14/11/2026) |
| Ramon Couto Santos | 001, 002 e 021 | [`usuarios/test_api.py`](../../src/backend_django/usuarios/test_api.py), [`usuarios/test_excluir_conta.py`](../../src/backend_django/usuarios/test_excluir_conta.py) | [relatorio-api-ramon.md](relatorio-api-ramon.md) (29/11/2026) |
| Lorrany Fagundes Campos da Silva | 008 e 023 | [`comunidades/test_api_lorrany.py`](../../src/backend_django/comunidades/test_api_lorrany.py) | [relatorio-api-lorrany.md](relatorio-api-lorrany.md) (03/12/2026) |
| João Pedro Dantas Magalhães | 003 e 011 | — | ⏳ Pendente |
| Fernando Yuri Vital de Aquino | 006 e 007 | — | ⏳ Pendente |
| Manoel Pinto | 010 e 018 | — | ⏳ Pendente |

### 2.3 Ferramentas de teste

- [Uso das ferramentas de teste](relatorio-ferramentas-teste.md) (03/12/2026) — relatório da equipe: SonarQube (análise estática), Playwright (ponta a ponta, em [`testes/e2e/`](../../testes/e2e)) e Locust (carga, em [`testes/carga/`](../../testes/carga)).
- Material de apoio em PDF, do Aaron: [SonarQube](ferramentas-sonarqube.pdf), [Playwright](ferramentas-playwright-e2e.pdf) e [relatório das ferramentas](relatorio-ferramentas-teste-aaron.pdf).

### 2.4 Usabilidade

- [Inspeção por Lista EURECA](inspecao-eureca.md) (16/09/2026) — 133 problemas encontrados pelos 6 avaliadores.
- [Avaliação empírica consolidada](avaliacao-empirica-consolidada.md) ([PDF](avaliacao-empirica-consolidada.pdf)) (29/11/2026) — sessões da equipe, totalização e comparação com a inspeção.
- Sessões individuais: [Aaron](avaliacao-empirica-aaron.md) ([PDF](avaliacao-empirica-aaron.pdf)) e [Ramon](avaliacao-empirica-ramon.md).

### 2.5 Segurança e acessibilidade

- [Blindagem de segurança](../seguranca/README.md) — proteções testadas em [`usuarios/test_seguranca.py`](../../src/backend_django/usuarios/test_seguranca.py).
- [Acessibilidade](../acessibilidade/README.md) — como usar e testar os recursos do CDU-029.

## 3. Testes automatizados

Execução completa em 04/12/2026: **backend com 318 testes, todos aprovados** (1 falha esperada, documentada no [relatório da Lorrany](relatorio-api-lorrany.md): o sistema ainda não exige nome de comunidade com 3 caracteres) e **frontend com 107 testes em 26 arquivos, todos aprovados**.

### 3.1 Backend (Django REST — `python manage.py test`)

| Arquivo | Testes | O que cobre |
| :--- | :---: | :--- |
| [usuarios/tests.py](../../src/backend_django/usuarios/tests.py) | 26 | Modelos e serializers de usuário, login e cadastro (CDU-001, CDU-002) e editar dados pessoais (CDU-018) |
| [usuarios/test_api.py](../../src/backend_django/usuarios/test_api.py) | 23 | API de cadastro (CDU-002), login (CDU-001), editar perfil (CDU-018), termo de consentimento (CDU-019) e guia condutor (CDU-026) |
| [usuarios/test_excluir_conta.py](../../src/backend_django/usuarios/test_excluir_conta.py) | 14 | Excluir conta e dados pessoais (CDU-021) |
| [usuarios/test_perfis.py](../../src/backend_django/usuarios/test_perfis.py) | 16 | Consulta de perfis (CDU-013) |
| [usuarios/test_moderacao_usuarios.py](../../src/backend_django/usuarios/test_moderacao_usuarios.py) | 24 | Denunciar usuário (CDU-031) e sancionar usuário (CDU-032) |
| [usuarios/test_seguranca.py](../../src/backend_django/usuarios/test_seguranca.py) | 21 | Limites de login e cadastro, bloqueio de conta, tokens, configuração de produção e páginas de erro |
| [comunidades/test_comunidade.py](../../src/backend_django/comunidades/test_comunidade.py) | 27 | Modelo e serializer de comunidade (CDU-006, CDU-008) |
| [comunidades/tests.py](../../src/backend_django/comunidades/tests.py) | 19 | Modelos e serializers de moderação, denúncias (CDU-024, CDU-025) e encontros (CDU-010) |
| [comunidades/test_api.py](../../src/backend_django/comunidades/test_api.py) | 39 | Restrição (CDU-024), denúncias (CDU-025), encontros e presença (CDU-005, CDU-010, CDU-030), gerenciar comunidade (CDU-012), postagens e comentários (CDU-007, CDU-023) |
| [comunidades/test_api_aaron.py](../../src/backend_django/comunidades/test_api_aaron.py) | 17 | Testes de API do Aaron: moderar conviventes e analisar denúncias (CDU-024, CDU-025) |
| [comunidades/test_api_lorrany.py](../../src/backend_django/comunidades/test_api_lorrany.py) | 19 | Testes de API da Lorrany: criar comunidade e interação em postagens (CDU-008, CDU-023) |
| [conteudos/tests.py](../../src/backend_django/conteudos/tests.py) | 9 | Modelos e serializers de conteúdo, tags e denúncias (CDU-003, CDU-011, CDU-022) |
| [conteudos/test_api.py](../../src/backend_django/conteudos/test_api.py) | 3 | Permissão de criação de tags (CDU-011) |
| [conteudos/test_salvos.py](../../src/backend_django/conteudos/test_salvos.py) | 2 | Artigos salvos por conta |
| [guias/tests.py](../../src/backend_django/guias/tests.py) | 20 | Modelo, publicação, busca e serializer dos guias visuais (CDU-033, CDU-034) |
| [guias/test_api.py](../../src/backend_django/guias/test_api.py) | 20 | API de consulta, edição, favoritos e progresso dos guias (CDU-033, CDU-034) |
| [principal/tests.py](../../src/backend_django/principal/tests.py) | 3 | Healthcheck da API e espera do banco |
| [principal/test_servicos_saude.py](../../src/backend_django/principal/test_servicos_saude.py) | 10 | Catálogo de serviços de saúde do mapa (CDU-009, CDU-020) |
| [principal/test_guias_demonstracao.py](../../src/backend_django/principal/test_guias_demonstracao.py) | 5 | Guias dos dados de demonstração |
| [principal/test_imagens_demonstracao.py](../../src/backend_django/principal/test_imagens_demonstracao.py) | 1 | Imagens dos dados de demonstração |
| **Total** | **318** | |

### 3.2 Frontend (Angular + Vitest — `npm test -- --watch=false`)

| Arquivo | Testes | O que cobre |
| :--- | :---: | :--- |
| [app.spec.ts](../../src/frontend-angular/src/app/app.spec.ts) | 2 | Componente raiz |
| [core/auth.interceptor.spec.ts](../../src/frontend-angular/src/app/core/auth.interceptor.spec.ts) | 4 | Envio e renovação do token JWT (CDU-001) |
| [core/auth.service.spec.ts](../../src/frontend-angular/src/app/core/auth.service.spec.ts) | 3 | Link do nome do autor para o perfil (CDU-013) |
| [core/role.guards.spec.ts](../../src/frontend-angular/src/app/core/role.guards.spec.ts) | 5 | Acesso por papel e termo de consentimento (CDU-019) |
| [core/guards-administrador.spec.ts](../../src/frontend-angular/src/app/core/guards-administrador.spec.ts) | 3 | Acesso de administrador à aba Pessoas e ao perfil |
| [core/guia.service.spec.ts](../../src/frontend-angular/src/app/core/guia.service.spec.ts) | 5 | Guia condutor (CDU-026) |
| [core/guias-pessoais.service.spec.ts](../../src/frontend-angular/src/app/core/guias-pessoais.service.spec.ts) | 8 | Favoritos e progresso dos guias (CDU-033) |
| [core/acessibilidade.service.spec.ts](../../src/frontend-angular/src/app/core/acessibilidade.service.spec.ts) | 2 | Preferências de acessibilidade (CDU-029) |
| [core/fotos.service.spec.ts](../../src/frontend-angular/src/app/core/fotos.service.spec.ts) | 3 | Fotos de perfil |
| [pages/cadastro/cadastro.spec.ts](../../src/frontend-angular/src/app/pages/cadastro/cadastro.spec.ts) | 4 | Confirmação de senha no autocadastro (CDU-002) |
| [pages/login/login.spec.ts](../../src/frontend-angular/src/app/pages/login/login.spec.ts) | 2 | Botão de login com o Google (CDU-001) |
| [pages/login/login-mensagens.spec.ts](../../src/frontend-angular/src/app/pages/login/login-mensagens.spec.ts) | 3 | Mensagens de erro do login (CDU-001) |
| [pages/inicio/inicio.spec.ts](../../src/frontend-angular/src/app/pages/inicio/inicio.spec.ts) | 6 | Página inicial do visitante, convivente e curador (CDU-028) |
| [pages/conteudo-educacional/conteudo-educacional.spec.ts](../../src/frontend-angular/src/app/pages/conteudo-educacional/conteudo-educacional.spec.ts) | 3 | Tela de conteúdo educacional (CDU-003) |
| [pages/guia-detalhe/guia-detalhe.spec.ts](../../src/frontend-angular/src/app/pages/guia-detalhe/guia-detalhe.spec.ts) | 5 | Detalhe do guia visual (CDU-033) |
| [pages/editor-guia/editor-guia.spec.ts](../../src/frontend-angular/src/app/pages/editor-guia/editor-guia.spec.ts) | 6 | Editor de guia visual do curador (CDU-034) |
| [pages/criar-comunidade/criar-comunidade.spec.ts](../../src/frontend-angular/src/app/pages/criar-comunidade/criar-comunidade.spec.ts) | 1 | Tela de criar comunidade (CDU-008) |
| [pages/perfil/perfil.spec.ts](../../src/frontend-angular/src/app/pages/perfil/perfil.spec.ts) | 6 | Excluir conta e dados pessoais (CDU-021) |
| [pages/perfil-consulta/perfil-consulta.spec.ts](../../src/frontend-angular/src/app/pages/perfil-consulta/perfil-consulta.spec.ts) | 5 | Perfil de outro usuário (CDU-013) |
| [pages/pessoas/pessoas.spec.ts](../../src/frontend-angular/src/app/pages/pessoas/pessoas.spec.ts) | 5 | Busca de pessoas (CDU-013) |
| [pages/nao-encontrado/nao-encontrado.spec.ts](../../src/frontend-angular/src/app/pages/nao-encontrado/nao-encontrado.spec.ts) | 1 | Página de erro 404 |
| [shared/administracao-perfil/administracao-perfil.spec.ts](../../src/frontend-angular/src/app/shared/administracao-perfil/administracao-perfil.spec.ts) | 4 | Sanções no perfil pelo administrador (CDU-032) |
| [shared/denunciar-usuario/denunciar-usuario.spec.ts](../../src/frontend-angular/src/app/shared/denunciar-usuario/denunciar-usuario.spec.ts) | 3 | Denunciar usuário (CDU-031) |
| [shared/mapa/mapa.service.spec.ts](../../src/frontend-angular/src/app/shared/mapa/mapa.service.spec.ts) | 7 | Endereço e local dos encontros no mapa (CDU-010) |
| [shared/texto-rico/texto-rico.spec.ts](../../src/frontend-angular/src/app/shared/texto-rico/texto-rico.spec.ts) | 7 | Renderização de texto rico e escape de HTML |
| [shared/editor-texto/marcacao.spec.ts](../../src/frontend-angular/src/app/shared/editor-texto/marcacao.spec.ts) | 4 | Conversão do editor visual |
| **Total** | **107** | **26 arquivos** |

### 3.3 Ponta a ponta e carga

| Ferramenta | Onde está | O que faz |
| :--- | :--- | :--- |
| Playwright | [`testes/e2e/tests/healthcheck.spec.ts`](../../testes/e2e/tests/healthcheck.spec.ts) | Navegador → nginx → Django → banco, no pipeline de CD |
| Locust | [`testes/carga/locustfile.py`](../../testes/carga/locustfile.py) | Usuários simultâneos na API (rodadas com 50 e 150 usuários) |

## 4. Como executar

```bash
cd src/backend_django
python manage.py test -v 2
```

```bash
cd src/frontend-angular
npm test -- --watch=false
```

Os dois conjuntos também rodam a cada push no GitHub Actions ([backend](../../.github/workflows/backend-ci.yml), [frontend](../../.github/workflows/frontend-ci.yml)). O teste ponta a ponta (Playwright) roda no pipeline de entrega ([relatório](../implantacao/relatorio-cd.md)) e o de carga está descrito em [`testes/carga/README.md`](../../testes/carga/README.md).

## 5. Evidências de execução

### 5.1 Execução de 22/10/2026

Backend — execução completa: 126 testes, todos aprovados.

![Backend completo](evidencias/testes-backend-0-resumo.png)

Backend — `usuarios.test_api` (21 testes, incluindo a confirmação de senha do cadastro):

![Backend usuarios API](evidencias/testes-backend-1a-usuarios-api.png)

Backend — `usuarios.tests` (26 testes):

![Backend usuarios modelos](evidencias/testes-backend-1b-usuarios-modelos.png)

Backend — `comunidades.tests` e `comunidades.test_api` (40 testes):

![Backend comunidades](evidencias/testes-backend-2-comunidades.png)

Backend — `comunidades.test_comunidade` e app `conteudos` (39 testes):

![Backend comunidades e conteudos](evidencias/testes-backend-3-comunidades-conteudos.png)

Frontend — 38 testes em 10 arquivos, todos aprovados:

![Frontend](evidencias/testes-frontend.png)

### 5.2 Teste de carga (Locust, 03/12/2026)

Gráficos das rodadas com 50 e 150 usuários em [`evidencias/locust/`](evidencias/locust); a análise está no [relatório das ferramentas](relatorio-ferramentas-teste.md).
