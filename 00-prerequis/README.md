# 00 · Prérequis

## Outils à installer

- [Minikube](https://minikube.sigs.k8s.io/docs/start/)
- [Helm](https://helm.sh/docs/intro/install/)
- [kubectl](https://kubernetes.io/docs/tasks/tools/)
- La CLI **Ray** côté poste élève (pour `ray job submit`) :
  ```bash
  pip install "ray[default]==2.36"
  ```
- Un accès **AWS S3** (bucket + clés) pour la persistance des artefacts/checkpoints.

## Démarrer le cluster

```bash
# Repartir d'un environnement propre
minikube delete

# Cluster local (ajuster CPU/mémoire selon la machine)
minikube start --cpus=7 --memory=10000

# (Optionnel) tableau de bord Kubernetes dans un autre terminal
minikube dashboard
```

## Ajouter les dépôts Helm

```bash
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo add kuberay https://ray-project.github.io/kuberay-helm/
helm repo update
```

## Vérifications rapides

```bash
kubectl get nodes          # le node minikube doit être Ready
helm repo list             # bitnami + kuberay présents
ray --version              # doit afficher 2.36.x
```
