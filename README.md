# MLflow + Ray sur Kubernetes

Module **Computing** — prise en main de Kubernetes via le déploiement de MLflow,
puis de l'entraînement distribué de modèles sur un cluster **Ray (KubeRay)**, le
tout en local sur **Minikube**.

À la fin du module, l'élève sait :

- déployer une stack **MLflow + PostgreSQL** sur Kubernetes ;
- lancer **Ray en local** (Train, Tune, scikit-learn) ;
- déployer un **cluster Ray** dans Kubernetes avec KubeRay ;
- **soumettre des jobs** d'entraînement (ML classique et deep learning) au cluster ;
- **tracer** les runs dans MLflow et **persister** les modèles sur **S3**.

> **Versions de référence** : KubeRay chart **1.6.2**, Ray **2.36**, MLflow **2.21.3**.

---

## ⚠️ Secrets — à lire avant de committer quoi que ce soit

Ce repo ne contient **aucun identifiant réel**. Les fichiers sensibles sont
fournis en `.example` et les vrais noms sont **gitignorés** :

| Fichier à créer (gitignoré)                                   | À partir de                          |
| ------------------------------------------------------------- | ------------------------------------ |
| `01-mlflow/mlflow-secrets.yaml`                               | `mlflow-secrets.example.yaml`        |
| `04-exercices/01-ml-distribue/runtime-avec-mlflow.yaml`       | `runtime-avec-mlflow.example.yaml`   |
| `04-exercices/02-deep-learning-distribue/runtime.yaml`        | `runtime.example.yaml`               |

Chacun copie le `.example`, remplit ses propres clés AWS / URI de base, et ne
commite **jamais** la version remplie.

---

## Arborescence

```
mlflow-ray-kubernetes/
├── 00-prerequis/          # Outils, minikube start, dépôts Helm
├── 01-mlflow/             # Déploiement MLflow + PostgreSQL sur k8s
├── 02-ray-local/          # Prise en main de Ray en local (notebooks)
├── 03-ray-cluster/        # KubeRay : Ray dans Kubernetes + jobs
├── 04-exercices/
│   ├── 01-ml-distribue/           # ML distribué (scikit-learn, fraude CB)
│   └── 02-deep-learning-distribue/# Deep learning distribué (CIFAR-10 + HPO)
└── docs/                  # Schéma d'architecture
```

Chaque dossier a son propre `README.md` détaillé. Ce fichier est le **fil rouge**.

---

## 0. Prérequis

Voir [`00-prerequis/`](00-prerequis/). En résumé :

```bash
minikube delete                          # repartir propre
minikube start --cpus=7 --memory=10000   # cluster local

# Dépôts Helm
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo add kuberay https://ray-project.github.io/kuberay-helm/
helm repo update
```

---

## 1. Déployer MLflow + PostgreSQL

Détails dans [`01-mlflow/`](01-mlflow/).

```bash
cd 01-mlflow

# PostgreSQL (backend store)
helm install mehdipostgres bitnami/postgresql -f config.yaml

# MLflow : préparer son secret puis appliquer les manifests
cp mlflow-secrets.example.yaml mlflow-secrets.yaml   # <-- éditer avec ses valeurs
kubectl apply -f mlflow-secrets.yaml
kubectl apply -f mlflow-deployment.yaml
kubectl apply -f mlflow-service.yaml

# Ouvrir l'UI MLflow
minikube service mlflow-service
```

---

## 2. Ray en local

Notebooks dans [`02-ray-local/`](02-ray-local/) : Ray Train, Ray Tune et
scikit-learn distribué **sur une seule machine**, pour comprendre l'API avant de
passer au cluster.

---

## 3. Déployer un cluster Ray (KubeRay 1.6.2)

Détails dans [`03-ray-cluster/`](03-ray-cluster/).

```bash
cd 03-ray-cluster

# Opérateur KubeRay
helm install kuberay-operator kuberay/kuberay-operator --version 1.6.2

# (optionnel) inspecter toutes les values par défaut du chart
helm show values kuberay/ray-cluster --version 1.6.2 > ray-cluster-values-full.yaml

# Cluster Ray (values du cours)
helm install raycluster kuberay/ray-cluster --version 1.6.2 -f clusters/ray-cluster.yaml
```

Exposer le dashboard / l'API Ray hors du cluster :

```bash
kubectl port-forward --address 0.0.0.0 service/raycluster-kuberay-head-svc 8265:8265
```

Dashboard Ray → http://127.0.0.1:8265

**Soumettre un job** (depuis un autre terminal, dans le dossier des scripts) :

```bash
ray job submit \
  --runtime-env runtime-envs/runtime-cours-ddl.yaml \
  --address "http://127.0.0.1:8265" \
  -- python ray_train_demo.py
```

Gérer les jobs :

```bash
ray job list --address="http://127.0.0.1:8265"
ray job stop <SUBMISSION_ID> --address="http://127.0.0.1:8265"
```

---

## 4. Exercices

- [`04-exercices/01-ml-distribue/`](04-exercices/01-ml-distribue/) — scikit-learn
  distribué sur Ray, détection de fraude carte bancaire, **avec et sans MLflow**.
- [`04-exercices/02-deep-learning-distribue/`](04-exercices/02-deep-learning-distribue/) —
  entraînement distribué **PyTorch/CIFAR-10** (ResNet-18) puis **hyperparamétrage
  Optuna** via Ray Tune, checkpoints persistés sur S3.

---

## Résultat attendu

| Composant   | Rôle                                                         |
| ----------- | ------------------------------------------------------------ |
| PostgreSQL  | backend store de MLflow                                      |
| MLflow      | trace les runs, stocke modèles & artefacts (S3)             |
| Ray         | exécute l'entraînement distribué dans Kubernetes            |
| S3          | persistance des artefacts MLflow et des checkpoints Ray     |

Suivi : Jobs → http://127.0.0.1:8265 · Expériences → UI MLflow.

---

## Architecture

Voir [`docs/architecture.md`](docs/architecture.md).

---

Happy coding ! 🚀
