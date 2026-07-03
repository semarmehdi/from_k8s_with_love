# 04.02 · Deep learning distribué (PyTorch sur Ray)

Entraînement distribué sur **CIFAR-10**, puis **hyperparamétrage** avec Ray Tune +
Optuna. Checkpoints et résultats persistés sur **S3**.

## Contenu

| Fichier                                            | Rôle                                              |
| -------------------------------------------------- | ------------------------------------------------- |
| `ray-cluster.yaml`                                 | Values du cluster Ray                             |
| `ray-cluster-torch.yaml`                           | Variante avec image torch pré-installée           |
| `runtime.example.yaml`                             | Gabarit runtime env (exercice 1 — à copier)       |
| `runtime-hyperparameter.yaml`                      | Runtime env pour le HPO (ajoute `optuna`)         |
| `train.py`                                         | ResNet-18 distribué (TorchTrainer) → checkpoint S3 |
| `train_hyperparameter.py`                          | CNN + Ray Tune + OptunaSearch                     |
| `01-autonomous-car-classification-solution.ipynb`  | Correction — classification                       |
| `02-autonomous-car-hyperparameter-solution.ipynb`  | Correction — hyperparamétrage                     |

## Exercice 1 — entraînement distribué

```bash
cp runtime.example.yaml runtime.yaml   # <-- remplir clés AWS + RAY_STORAGE_PATH
ray job submit --runtime-env runtime.yaml \
  --address "http://127.0.0.1:8265" -- python train.py
```

> `train.py` lit le bucket de persistance depuis la variable d'env
> **`RAY_STORAGE_PATH`** (définie dans `runtime.yaml`). Aucun bucket n'est codé en dur.

## Exercice 2 — hyperparamétrage

```bash
# runtime-hyperparameter.yaml ajoute optuna aux dépendances
ray job submit --runtime-env runtime-hyperparameter.yaml \
  --address "http://127.0.0.1:8265" -- python train_hyperparameter.py
```

## Résultat attendu

- Jobs visibles et suivis dans le dashboard Ray (http://127.0.0.1:8265).
- Poids / checkpoints récupérés dans votre bucket S3.
- Pour arrêter un job trop long :
  ```bash
  ray job list --address="http://127.0.0.1:8265"
  ray job stop <SUBMISSION_ID> --address="http://127.0.0.1:8265"
  ```
