# TeVejo no Kubernetes (K3s)

Namespace `tevejo`. Cada componente tem a sua pasta, e cada dupla cuida da sua:

| Pasta | Responsável | Conteúdo |
|---|---|---|
| `namespace.yaml`, `rbac/` | integração (as duas duplas) | namespace e ServiceAccount `deployer` (permissão só no namespace) |
| `db/` | backend | Postgres (StatefulSet + PVC + Service `db`) |
| `backend/` | backend | ConfigMap, Job de migrations, Deployment (Gunicorn), Service **ClusterIP** `backend:8000` |
| `frontend/` | frontend | Deployment (nginx) e Service NodePort — `BACKEND_HOST=backend:8000` |

## Preparar o cluster (uma vez, quem tem acesso à Azure)

1. Duas VMs Ubuntu na mesma VNet. NSG: 22, 6443 (API, para o CD) e 30080/30443 (NodePort do frontend).
2. Servidor: `curl -sfL https://get.k3s.io | sh -s - --tls-san <IP-PÚBLICO>`
3. Segundo nó: `curl -sfL https://get.k3s.io | K3S_URL=https://<IP-PRIVADO-SERVIDOR>:6443 K3S_TOKEN=$(sudo cat /var/lib/rancher/k3s/server/node-token  # no servidor) sh -`
4. No servidor (`sudo k3s kubectl ...`, ou `export KUBECONFIG=/etc/rancher/k3s/k3s.yaml`):
   ```bash
   kubectl apply -f infra/k8s/namespace.yaml
   kubectl -n tevejo create secret generic tevejo-secrets \
     --from-literal=DJANGO_SECRET_KEY="$(python3 -c 'import secrets;print(secrets.token_urlsafe(64))')" \
     --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 16)" \
     --from-literal=DJANGO_ADMIN_URL="$(openssl rand -hex 6)"
   kubectl apply -f infra/k8s/rbac/deployer.yaml
   ./infra/k8s/rbac/gerar-kubeconfig.sh https://<IP-PÚBLICO>:6443      # imprime base64
   ```
   O Secret `tevejo-secrets` **nunca** vai para o Git.
5. Em GitHub → Settings → Secrets and variables → Actions, criar:
   `DOCKERHUB_USERNAME` (`ramoncout0`), `DOCKERHUB_TOKEN` e `KUBE_CONFIG` (a saída do script).
6. Na aba **Variables** da mesma tela, criar `DEPLOY_K8S` = `true`. Sem ela, o deploy é pulado. Ao desligar o cluster, mude para `false`.
7. Ajustar `DJANGO_CSRF_TRUSTED_ORIGINS` em `infra/k8s/backend/configmap.yaml` para `http://<IP-DO-NÓ>:30080`.

## Fluxo (backend)

push em `main` → CI (testes, build, push `ramoncout0/tevejo-backend:<sha>`) → CD (kubeconfig do secret →
Job de migrations → `kubectl apply` do Deployment com a imagem `<sha>` → `rollout status` e `get pods`).
O Kubernetes enxerga a versão nova porque a **tag da imagem muda a cada commit** (nunca `latest`) e o
Deployment faz rolling update (`maxUnavailable: 0`).

Rodar o CD de outra branch: Actions → "CI/CD Backend" → Run workflow.

## Limitações conhecidas
- Uploads de mídia ficam em `emptyDir` por réplica: compartilhar entre nós exigiria armazenamento RWX.
- Senhas e chaves só existem no Secret do cluster e nos GitHub Secrets.
