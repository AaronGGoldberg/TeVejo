# Arquitetura do TeVejo

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN

Os diagramas C4 têm o código-fonte em PlantUML (`.puml`) ao lado da imagem. Os diagramas da visão de desenvolvimento têm o arquivo do Astah (`.asta`) ao lado da imagem.

## 1. Modelo C4

### 1.1 Contexto

![Diagrama de contexto do TeVejo](c4/c4-contexto.png)

Fonte: [c4-contexto.puml](c4/c4-contexto.puml)

### 1.2 Containers

![Diagrama de containers do TeVejo](c4/c4-containers.png)

Fonte: [c4-containers.puml](c4/c4-containers.puml)

### 1.3 Componentes do backend

![Diagrama de componentes do backend](c4/c4-componentes-backend.png)

Fonte: [c4-componentes-backend.puml](c4/c4-componentes-backend.puml)

### 1.4 Componentes do frontend

![Diagrama de componentes do frontend](c4/c4-componentes-frontend.png)

Fonte: [c4-componentes-frontend.puml](c4/c4-componentes-frontend.puml)

## 2. Visão de desenvolvimento

### 2.1 Diagrama geral de pacotes (frontend e backend)

![Diagrama geral de pacotes](desenvolvimento/diagrama-geral-de-pacotes.png)

Fonte: [diagrama-geral-de-pacotes.asta](desenvolvimento/diagrama-geral-de-pacotes.asta)

### 2.2 Backend (Django REST)

![Visão de desenvolvimento do backend](desenvolvimento/visao-desenvolvimento-backend.png)

Fonte: [visao-desenvolvimento-backend.asta](desenvolvimento/visao-desenvolvimento-backend.asta)

### 2.3 Frontend (Angular)

![Visão de desenvolvimento do frontend](desenvolvimento/visao-desenvolvimento-frontend.png)

Fonte: [visao-desenvolvimento-frontend.asta](desenvolvimento/visao-desenvolvimento-frontend.asta)

### 2.4 Estrutura de pastas

![Estrutura de pastas do projeto](desenvolvimento/estrutura-de-pastas.png)

## 3. Implantação

A implantação (Docker Compose, GitHub Actions e Azure) está descrita em [implantacao/relatorio-cd.md](../implantacao/relatorio-cd.md).
