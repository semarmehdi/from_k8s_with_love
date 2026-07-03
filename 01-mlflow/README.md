# 01 · MLflow + PostgreSQL sur Kubernetes

Déploiement de MLflow (backend PostgreSQL, artefacts sur S3) dans Minikube.

## Contenu

| Fichier                          | Rôle                                                        |
| -------------------------------- | ----------------------------------------------------------- |
| `config.yaml`                    | Values Helm pour PostgreSQL (user/password/db)              |
| `mlflow-secrets.example.yaml`    | Gabarit du Secret (URI DB, bucket S3, clés AWS)             |
| `mlflow-deployment.yaml`         | Deployment MLflow (2 réplicas)                              |
| `mlflow-service.yaml`            | Service `ClusterIP` exposant MLflow (port 80 → 8080)        |
| `docker/`                        | Image MLflow custom (Dockerfile + requirements)             |
| `test-mlflow.ipynb`              | Notebook de test de connexion / premier run                 |
| `reference/postgres-values-full.yaml` | Dump `helm show values` du chart Postgres (référence) |

## Déploiement

```bash
# 1) PostgreSQL (backend store)
helm install mehdipostgres bitnami/postgresql -f config.yaml
```

`config.yaml` :

```yaml
global:
  postgresql:
    auth:
      username: "mehdi"
      password: "rocket"
      database: "mehdidb"
```

```bash
# 2) Secret MLflow : copier le gabarit et le remplir
cp mlflow-secrets.example.yaml mlflow-secrets.yaml
#   -> éditer BACKEND_STORE_URI, ARTIFACT_ROOT, AWS_ACCESS_KEY_ID/SECRET
```

Format de l'URI backend si Postgres est **dans le cluster** :

```
postgresql://<user>:<password>@<release>-postgresql.default.svc.cluster.local:5432/<db>
```

> Exemple avec la release `mehdipostgres` :
> `postgresql://mehdi:rocket@mehdipostgres-postgresql.default.svc.cluster.local:5432/mehdidb`

```bash
# 3) Appliquer MLflow
kubectl apply -f mlflow-secrets.yaml
kubectl apply -f mlflow-deployment.yaml
kubectl apply -f mlflow-service.yaml

# 4) Ouvrir l'UI
minikube service mlflow-service
```

## À propos de l'image MLflow

`mlflow-deployment.yaml` référence une image publique (`mehdisemar2/mlflowmehdi`).
Pour utiliser la vôtre (ou une image compatible avec votre OS/arch), reconstruisez
depuis `docker/` puis remplacez le champ `image:` :

```bash
cd docker
docker build -t <votre-repo>/mlflow:latest .
docker push <votre-repo>/mlflow:latest
```
