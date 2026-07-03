# 03 · Cluster Ray dans Kubernetes (KubeRay 1.6.2)

Déploiement d'un cluster Ray via KubeRay, puis soumission de jobs.

## Contenu

```
03-ray-cluster/
├── clusters/                 # Values Helm pour le ray-cluster
│   ├── ray-cluster.yaml            # config du cours (head 5cpu/6Gi, 2 workers)
│   ├── ray-cluster-steroide.yaml   # variante (head 8Gi, 1 worker léger)
│   └── ray-cluster-torch.yaml      # image custom avec torch pré-installé
├── notebooks/                # Notebooks "sur cluster"
│   ├── 02-train-on-ray-cluster.ipynb
│   ├── 03-ray-cluster-scikit-learn.ipynb
│   └── 04-tune-on-ray-cluster.ipynb
├── runtime-envs/
│   └── runtime-cours-ddl.yaml      # runtime env de démo (ray[train]==2.36, torch...)
├── docker/                   # Images Ray custom (voir plus bas)
└── reference/
    └── ray-cluster-values-full-1.6.2.yaml   # dump helm show values (référence)
```

## Déploiement

```bash
# Opérateur KubeRay
helm install kuberay-operator kuberay/kuberay-operator --version 1.6.2

# (optionnel) voir toutes les values par défaut du chart
helm show values kuberay/ray-cluster --version 1.6.2 > ray-cluster-values-full.yaml

# Cluster Ray avec les values du cours
helm install raycluster kuberay/ray-cluster --version 1.6.2 -f clusters/ray-cluster.yaml
```

Exposer l'API / le dashboard :

```bash
kubectl port-forward --address 0.0.0.0 service/raycluster-kuberay-head-svc 8265:8265
```

→ http://127.0.0.1:8265

## Soumettre un job

Depuis un autre terminal, dans le dossier contenant le script + le runtime :

```bash
ray job submit \
  --runtime-env runtime-envs/runtime-cours-ddl.yaml \
  --address "http://127.0.0.1:8265" \
  -- python ../02-ray-local/scripts/ray_train_demo.py
```

`runtime-envs/runtime-cours-ddl.yaml` :

```yaml
---
working_dir: "./"
pip:
  - "ray[train]==2.36"
  - torch
  - torchvision
  - numpy
```

Gérer les jobs :

```bash
ray job list --address="http://127.0.0.1:8265"
ray job stop <SUBMISSION_ID> --address="http://127.0.0.1:8265"
```

## Images Ray custom (`docker/`)

Utiles quand on veut éviter de réinstaller torch à chaque job (via le runtime env)
en le pré-embarquant dans l'image du cluster (`ray-cluster-torch.yaml`).

| Fichier                          | Base                                   | Cas d'usage                     |
| -------------------------------- | -------------------------------------- | ------------------------------- |
| `Dockerfile.rayproject-cu128`    | `rayproject/ray:nightly-py310-cu128`   | Image officielle Ray + torch CPU |
| `Dockerfile.python-arm64`        | `python:3.10` + `ray==2.10.0`          | Build **ARM64** (Apple Silicon) |

```bash
cd docker
docker build -f Dockerfile.rayproject-cu128 -t <votre-repo>/ray-torch:latest .
docker push <votre-repo>/ray-torch:latest
# puis renseigner image.repository / image.tag dans clusters/ray-cluster-torch.yaml
```
