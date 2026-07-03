# 02 · Ray en local

Prise en main de l'API Ray **sur une seule machine**, avant de passer au cluster.
Chaque notebook installe ses dépendances dans sa première cellule.

## Notebooks

| Notebook                          | Sujet                                                       |
| --------------------------------- | ----------------------------------------------------------- |
| `00-ray-train-local.ipynb`        | Ray Train : les 4 concepts (train_func, scaling, report, checkpoint) |
| `01-introduction-to-ray.ipynb`    | Ray + scikit-learn en local (`register_ray`, `joblib`)      |
| `02-ray-tune-local.ipynb`         | Ray Tune : hyperparamétrage avec OptunaSearch               |

## Scripts (`scripts/`)

| Script                  | Description                                                     |
| ----------------------- | -------------------------------------------------------------- |
| `ray_train_demo.py`     | Entraînement distribué PyTorch (ResNet-18 / FashionMNIST)      |
| `ray_train_sklearn.py`  | SVC sur `load_digits` avec backend Ray pour joblib             |
| `ray_tune_demo.py`      | Ray Tune + Optuna (CNN / MNIST) — **API Ray 2.36**             |
| `ray_tune_2.56.py`      | Même exemple porté sur l'**API Ray 2.56** (`tune.report`, `tune.RunConfig`) |

> **Note de version** : entre 2.36 et 2.56, l'API Tune change
> (`train.report` → `tune.report`, `train.RunConfig` → `tune.RunConfig`).
> Les deux variantes sont fournies pour illustrer la migration.
