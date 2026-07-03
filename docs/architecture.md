# Architecture

> Déposez ici votre export Excalidraw (`architecture.png` ou `.svg`) et
> décommentez la ligne ci-dessous pour l'afficher :
>
> <!-- ![Architecture](architecture.png) -->

## Vue d'ensemble

Tout tourne dans un **cluster Minikube** unique. Deux briques cohabitent :

```
                          ┌─────────────────────────── Minikube (Kubernetes) ───────────────────────────┐
                          │                                                                              │
   Poste de l'élève       │   ┌───────────────┐        ┌──────────────────────────────┐                 │
   ┌───────────────┐      │   │  PostgreSQL   │◀───────│  MLflow (Deployment x2)       │                 │
   │ navigateur    │──────┼──▶│  (Bitnami)    │  SQL   │  Service: mlflow-service:80   │                 │
   │  UI MLflow    │      │   └───────────────┘        └──────────────┬───────────────┘                 │
   │  UI Ray :8265 │      │                                            │ artefacts / modèles             │
   └──────┬────────┘      │   ┌──────────────────────────────┐        │                                 │
          │               │   │  Ray cluster (KubeRay 1.6.2)  │        ▼                                 │
          │ port-forward  │   │  head + workers               │   ┌──────────┐                          │
          └───────────────┼──▶│  head-svc:8265 (jobs API)     │   │   S3     │                          │
        ray job submit    │   └──────────────────────────────┘   │ (AWS)    │                          │
                          │            │  checkpoints / poids  ──▶└──────────┘                          │
                          └────────────┼─────────────────────────────────────────────────────────────┘
                                       │
                          Les workers Ray joignent MLflow via le DNS INTERNE :
                          http://mlflow-service.default.svc.cluster.local
```

## Flux

1. **PostgreSQL** est déployé via Helm (Bitnami) et sert de *backend store* à MLflow.
2. **MLflow** tourne en Deployment, exposé par un Service `ClusterIP` (`mlflow-service`).
   Ses artefacts (modèles, plots) partent sur **S3**.
3. **KubeRay** déploie un cluster Ray (1 head + N workers). Le head expose l'API
   des jobs sur le port **8265**.
4. L'élève **`port-forward`** le head pour soumettre des jobs depuis son poste
   (`ray job submit`), et pour consulter le dashboard Ray.
5. Pendant l'entraînement, les workers Ray **loggent dans MLflow** en passant par
   le DNS interne du Service (`mlflow-service.default.svc.cluster.local`) et
   **persistent** checkpoints / poids sur **S3**.

## Points d'attention pédagogiques

- **DNS interne vs externe** : les jobs joignent MLflow par le DNS *interne* du
  cluster, pas par `localhost`. C'est la différence clé à faire comprendre.
- **`port-forward`** n'expose QUE ce dont l'élève a besoin (dashboard/API 8265),
  le reste du cluster reste privé.
- **Persistance** : sans `storage_path` S3, les checkpoints Ray sont perdus quand
  les pods redémarrent.
