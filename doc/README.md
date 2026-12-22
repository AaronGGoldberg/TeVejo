# Documentação do TeVejo

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN

Índice de todos os artefatos do projeto, agrupados por tema. Cada pasta guarda o documento em Markdown e, quando houver, as imagens e os arquivos-fonte (Astah, PlantUML, draw.io) com o mesmo nome.

## 1. Gestão do projeto

| Artefato | Arquivo |
| :--- | :--- |
| Termo de abertura do projeto | [projeto/termo-de-abertura.pdf](projeto/termo-de-abertura.pdf) |
| Registro das partes interessadas | [projeto/registro-partes-interessadas.pdf](projeto/registro-partes-interessadas.pdf) |
| Backlog do produto | [projeto/backlog-do-produto.pdf](projeto/backlog-do-produto.pdf) |
| Planejamento de entregas parciais | [projeto/planejamento-entregas-parciais.md](projeto/planejamento-entregas-parciais.md) |
| Status report | [projeto/status-report.pdf](projeto/status-report.pdf) |
| Lista de riscos do produto | [riscos/lista-riscos.md](riscos/lista-riscos.md) |
| Riscos da equipe e do projeto | [riscos/documento-de-risco.md](riscos/documento-de-risco.md) |

## 2. Requisitos

| Artefato | Arquivo |
| :--- | :--- |
| Documento de visão | [visao/doc-visao.md](visao/doc-visao.md) |
| Glossário | [glossario/glossario.md](glossario/glossario.md) |
| Modelo de casos de uso (diagrama e lista dos CDUs) | [cdu/cdu.md](cdu/cdu.md) |
| Protótipos de interface | [prototipos/prototipos.md](prototipos/prototipos.md) |

## 3. Análise, projeto e arquitetura

| Artefato | Arquivo |
| :--- | :--- |
| Modelo de domínio | [dominio/dominio.md](dominio/dominio.md) |
| Modelo de dados (ER, relacional e dicionário) | [bd/bd.md](bd/bd.md) |
| Arquitetura (C4 e visão de desenvolvimento) | [arquitetura/README.md](arquitetura/README.md) |
| Orientação para organizar as aplicações Django | [projeto/orientacao.md](projeto/orientacao.md) |

## 4. Testes e qualidade

O índice completo dos testes, com os relatórios de cada integrante, está em [testes/README.md](testes/README.md).

| Artefato | Arquivo |
| :--- | :--- |
| Casos de teste (classes de equivalência e valor limite) | [testes/casos-de-teste.md](testes/casos-de-teste.md) |
| Cobertura de requisitos e de código | [testes/cobertura-requisitos.md](testes/cobertura-requisitos.md) · [testes/cobertura-codigo.md](testes/cobertura-codigo.md) |
| Testes de API por integrante | [testes/testes-api-equipe.md](testes/testes-api-equipe.md) |
| Ferramentas de teste (SonarQube, Playwright e Locust) | [testes/relatorio-ferramentas-teste.md](testes/relatorio-ferramentas-teste.md) |
| Inspeção de usabilidade (Lista EURECA) | [testes/inspecao-eureca.md](testes/inspecao-eureca.md) |
| Avaliação empírica de usabilidade | [testes/avaliacao-empirica-consolidada.md](testes/avaliacao-empirica-consolidada.md) |
| Segurança (blindagem e auditoria) | [seguranca/README.md](seguranca/README.md) |
| Acessibilidade (como usar e testar) | [acessibilidade/README.md](acessibilidade/README.md) |

## 5. Integração, entrega e implantação

| Artefato | Arquivo |
| :--- | :--- |
| Pipeline de integração contínua (GitHub Actions e Docker Hub) | [implantacao/pipeline-ci-cd.md](implantacao/pipeline-ci-cd.md) ([PDF](implantacao/pipeline-ci-cd.pdf)) |
| Relatório técnico da entrega contínua no Azure | [implantacao/relatorio-cd.md](implantacao/relatorio-cd.md) |
| Preparação para a produção: Gunicorn, NGINX e HTTPS (Tarefa 4) | [implantacao/producao-https/relatorio-tarefa4.md](implantacao/producao-https/relatorio-tarefa4.md) · [roteiro das evidências](implantacao/producao-https/roteiro-evidencias.md) |
| HTTPS local: certificados e verificação | [../src/frontend-angular/certs/README.md](../src/frontend-angular/certs/README.md) |
| Kubernetes: relatório técnico (Tarefa 5) | [implantacao/kubernetes/relatorio-tarefa5.md](implantacao/kubernetes/relatorio-tarefa5.md) ([PDF com evidências](implantacao/kubernetes/evidencias/Evidencias-e-Relatorio-Tarefa5.pdf)) |
| Kubernetes: manifestos e preparo do cluster | [../infra/k8s/README.md](../infra/k8s/README.md) |
| Passo a passo do Azure App Service (pipeline anterior) | [../infra/azure/README.md](../infra/azure/README.md) |

## 6. Guia do desenvolvedor

- [Guia do desenvolvedor](guia-ds/guia.md) — configuração do GitHub, clone do projeto e fluxo de trabalho com o Git.

## 7. Apresentação

- [Roteiro da apresentação em vídeo](apresentacao/roteiro.md) — falas e tempos de cada pessoa. O vídeo fica fora do Git por causa do tamanho.

## Padrão dos arquivos

- Nomes em minúsculas, sem acentos e sem espaços, com palavras separadas por hífen (`relatorio-api-ramon.md`).
- Cada pasta tem um Markdown principal; imagens e fontes de diagramas ficam ao lado dele com nome descritivo (`diagrama-sequencia.png`, `diagrama-sequencia.asta`).
- Relatórios começam com título, projeto, disciplina, autor e data.
- Datas no formato `dd/mm/aaaa`.
