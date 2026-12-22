#!/usr/bin/env bash
# Cria um cluster Kubernetes (K3s via k3d: 1 servidor + 2 agentes = 3 nós) no seu PC/servidor,
# prepara o namespace "tevejo", o Secret, o RBAC e gera o KUBE_CONFIG para o GitHub.
# Não precisa de sudo. Precisa de Docker funcionando para o seu usuário.
#
#   ./infra/k8s/instalar-cluster-local.sh        (rode na raiz do repositório)
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
BIN="$HOME/ferramentas/k8s"
CLUSTER=tevejo
mkdir -p "$BIN"; export PATH="$BIN:$PATH"

docker info >/dev/null 2>&1 || { echo "Docker não responde para o seu usuário. Tente: sg docker -c \"$0\""; exit 1; }

# 1) Ferramentas (kubectl e k3d), baixadas dos sites oficiais; kubectl é verificado por sha256.
if ! command -v kubectl >/dev/null; then
  V=$(curl -fsSL https://dl.k8s.io/release/stable.txt)
  curl -fsSL -o "$BIN/kubectl" "https://dl.k8s.io/release/$V/bin/linux/amd64/kubectl"
  echo "$(curl -fsSL https://dl.k8s.io/release/$V/bin/linux/amd64/kubectl.sha256)  $BIN/kubectl" | sha256sum -c -
  chmod +x "$BIN/kubectl"
fi
if ! command -v k3d >/dev/null; then
  curl -fsSL -o "$BIN/k3d" https://github.com/k3d-io/k3d/releases/latest/download/k3d-linux-amd64
  chmod +x "$BIN/k3d"
fi
kubectl version --client | head -1; k3d version | head -1

# 2) Cluster: 3 nós. A porta 30080 do PC chega ao NodePort do frontend.
if ! k3d cluster list | grep -q "^$CLUSTER "; then
  k3d cluster create "$CLUSTER" --servers 1 --agents 2 -p "30080:30080@loadbalancer" --wait
fi
kubectl config use-context "k3d-$CLUSTER" >/dev/null
kubectl get nodes -o wide

# 3) Namespace, Secret e RBAC (o Secret só é criado se ainda não existir; nunca vai para o Git).
kubectl apply -f "$RAIZ/infra/k8s/namespace.yaml"
if ! kubectl -n tevejo get secret tevejo-secrets >/dev/null 2>&1; then
  kubectl -n tevejo create secret generic tevejo-secrets \
    --from-literal=DJANGO_SECRET_KEY="$(python3 -c 'import secrets;print(secrets.token_urlsafe(64))')" \
    --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 16)" \
    --from-literal=DJANGO_ADMIN_URL="$(openssl rand -hex 6)"
fi
kubectl apply -f "$RAIZ/infra/k8s/rbac/deployer.yaml"
sleep 3

# 4) KUBE_CONFIG para o GitHub (runner self-hosted na mesma máquina alcança a API local).
API=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
KCFG=$("$RAIZ/infra/k8s/rbac/gerar-kubeconfig.sh" "$API")
echo "$KCFG" > "$HOME/.tevejo-kube-config.b64"; chmod 600 "$HOME/.tevejo-kube-config.b64"

cat <<FIM

======================= PRONTO =======================
Nós do cluster: kubectl get nodes
Em GitHub > tads-cnat/tevejo > Settings > Secrets and variables > Actions, crie:
  KUBE_CONFIG         = conteúdo de ~/.tevejo-kube-config.b64   (cat ~/.tevejo-kube-config.b64)
  DOCKERHUB_USERNAME  = ramoncout0
  DOCKERHUB_TOKEN     = (token do Docker Hub)
Na aba Variables da mesma tela, crie DEPLOY_K8S = true (sem ela o deploy é pulado).

Runner self-hosted (necessário para o CD): Settings > Actions > Runners > New self-hosted runner (Linux),
siga os comandos de lá nesta máquina e deixe rodando (./run.sh). A máquina precisa de: sudo apt install gettext-base
Depois: Actions > CI/CD Backend > Run workflow. Site: http://localhost:30080
FIM
