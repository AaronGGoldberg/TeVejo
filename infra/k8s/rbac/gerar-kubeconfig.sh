#!/bin/sh
# Gera o kubeconfig (em base64, uma linha) da ServiceAccount "deployer", para guardar no
# GitHub Secrets como KUBE_CONFIG. Rode NO nó servidor do cluster, depois de aplicar rbac/deployer.yaml.
#
#   ./gerar-kubeconfig.sh https://<IP-PÚBLICO-DO-SERVIDOR>:6443
set -eu
SERVER="${1:?uso: $0 https://<ip-publico>:6443}"
NS=tevejo
TOKEN=$(kubectl -n "$NS" get secret deployer-token -o jsonpath='{.data.token}' | base64 -d)
CA=$(kubectl -n "$NS" get secret deployer-token -o jsonpath='{.data.ca\.crt}')
cat <<KUBECONFIG | base64 -w0
apiVersion: v1
kind: Config
clusters:
  - name: tevejo
    cluster:
      server: ${SERVER}
      certificate-authority-data: ${CA}
users:
  - name: deployer
    user:
      token: ${TOKEN}
contexts:
  - name: tevejo
    context: {cluster: tevejo, user: deployer, namespace: ${NS}}
current-context: tevejo
KUBECONFIG
echo
