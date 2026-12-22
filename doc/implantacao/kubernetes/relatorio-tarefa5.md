# Relatório técnico — TeVejo no Kubernetes

**Equipe:** Backend: Ramon Couto, Lorrany Fagundes, Aaron Goldberg · Frontend: Manoel Pinto Junior, Fernando Yuri, João Pedro · **PDS associado:** TeVejo · **Disciplina:** Desenvolvimento de Sistemas Corporativos (DSC)

**Ambiente:** cluster K3s (via k3d) com 3 nós (1 servidor + 2 agentes) na máquina do Ramon, com autorização do professor. CI na nuvem (GitHub Actions) e CD em *runner self-hosted* na mesma máquina. Registry: Docker Hub (`ramoncout0/tevejo-backend` e `-frontend`).

## 1. Fluxo do código-fonte à implantação
Um push na `main` dispara o CI de cada componente (backend e frontend têm workflows próprios): testes, build da imagem Docker e push para o Docker Hub com a tag **= hash do commit** (nunca só `latest`). O job de CD (`deploy`), no mesmo workflow, usa essa imagem: aplica os manifestos versionados em `infra/k8s/` (`envsubst` insere a imagem), roda as migrations em um Job, atualiza o Deployment e confere o resultado com `kubectl rollout status` e `kubectl get pods`. Nenhum comando é executado manualmente.

## 2. Acesso seguro do CD ao cluster
O pipeline usa o kubeconfig de uma **ServiceAccount (`deployer`) com Role restrita ao namespace `tevejo`**, guardado como GitHub Secret (`KUBE_CONFIG`), junto de `DOCKERHUB_USERNAME` e `DOCKERHUB_TOKEN`. Verificamos que o `deployer` altera Deployments, mas não lê Secrets nem acessa outros namespaces. A API do cluster não é exposta na internet: o runner roda na mesma máquina. Senhas do Django e do Postgres existem só no Secret `tevejo-secrets` do cluster. Nada disso está no repositório.

## 3. Como o Kubernetes usa a nova versão da imagem
A tag da imagem muda a cada commit. O `kubectl apply` altera o template do Pod, e o Deployment faz *rolling update* (`maxUnavailable: 0`): sobe Pods novos, espera o *readinessProbe* (`/api/health/`) e só então remove os antigos. Evidência: o backend passou a expor a versão no `/api/health/` (hash do commit via `APP_VERSION`); antes do push a resposta era `"versao":"dev"` e depois `"versao":"dc39c65c…"`, e o histórico do Deployment avançou para a revisão 3.

## 4. Comunicação entre frontend e backend
O frontend (nginx) é exposto por um Service **NodePort** (30080). O nginx faz proxy reverso de `/api` para o Service **ClusterIP** `backend`, pelo DNS do cluster (`backend.tevejo.svc.cluster.local:8000`), onde o Gunicorn atende; o backend chega ao Postgres pelo Service `db`. Não há `hostNetwork`, `hostPort` nem IP de Pod. Os Pods ficam em nós diferentes (*podAntiAffinity*) e a aplicação continua funcionando; ao apagarmos os Pods do backend, o Deployment os recriou e a API seguiu respondendo.

## 5. Dificuldades e soluções
- **Nome do backend no nginx:** o `resolver` do nginx não usa o *search path* do cluster; o nome curto `backend` não resolvia. Usamos o nome completo (`…svc.cluster.local`).
- **Probes e `ALLOWED_HOSTS`:** o Django recusava o IP do Pod no probe; enviamos `Host: localhost` e incluímos o nome do Service nos hosts permitidos.
- **Migrations concorrentes:** com 2 réplicas, rodar `migrate` no início de cada uma conflita; movemos para um Job por versão que o pipeline aguarda.
- **Permissão mínima × teste do pipeline:** o passo `kubectl get nodes` falhou (recurso de cluster); trocamos por um comando do namespace.
- **Runner sobrescrevia o `~/.kube/config`:** o CD gravava o kubeconfig restrito no HOME do runner e apagava o acesso de administrador; o workflow passou a usar um arquivo temporário (`$RUNNER_TEMP`).
- **Secrets por repositório e falta de admin:** sem permissão de admin no repositório da turma para registrar o runner, o pipeline foi executado em um *fork*, com secrets criados nele.
- **Limitação conhecida:** uploads de mídia ficam em `emptyDir` por réplica; compartilhar entre nós exigiria armazenamento RWX.
