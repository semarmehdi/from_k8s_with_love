# 04.01 · ML distribué (scikit-learn sur Ray)

Détection de fraude carte bancaire : `RandomForest` + `GridSearchCV` distribué sur
Ray via le backend joblib, **avec et sans** tracking MLflow.

## Contenu

| Fichier                             | Rôle                                                       |
| ----------------------------------- | ---------------------------------------------------------- |
| `ray-cluster.yaml`                  | Values du cluster Ray pour cet exercice                    |
| `runtime-sans-mlflow.yaml`          | Runtime env sans tracking                                  |
| `runtime-avec-mlflow.example.yaml`  | Gabarit runtime env **avec** MLflow (à copier + remplir)   |
| `ray_train.py`                      | Échauffement : SVC sur `load_digits` (joblib + Ray)        |
| `ray_train_steroide.py`             | `RandomizedSearchCV` distribué sur SVC                     |
| `correction_sans_mlflow.py`         | Pipeline fraude CB, sans MLflow                            |
| `correction_avec_mlflow.py`         | Idem + `autolog`, signature, `log_model`, alias production |

## Lancer

```bash
# Sans MLflow
ray job submit --runtime-env runtime-sans-mlflow.yaml \
  --address "http://127.0.0.1:8265" -- python correction_sans_mlflow.py

# Avec MLflow (copier d'abord le gabarit)
cp runtime-avec-mlflow.example.yaml runtime-avec-mlflow.yaml   # <-- remplir les clés
ray job submit --runtime-env runtime-avec-mlflow.yaml \
  --address "http://127.0.0.1:8265" -- python correction_avec_mlflow.py
```

## Points clés

- `ray.init(address="auto")` : le script s'attache au cluster Ray existant.
- `MLFLOW_TRACKING_URI` pointe vers le **DNS interne** du Service MLflow
  (`http://mlflow-service.default.svc.cluster.local`), pas vers `localhost`.
- La version « avec MLflow » enregistre le modèle dans le **Model Registry**
  (`fraud_detect`) et pose l'alias `production`.
