# 04 · Exercices

Deux exercices d'entraînement distribué sur le cluster Ray (section 03), avec
tracking MLflow (section 01) et persistance S3.

| Dossier                           | Thème                          | Stack                                   |
| --------------------------------- | ------------------------------ | --------------------------------------- |
| `01-ml-distribue/`                | ML distribué (fraude CB)       | scikit-learn + Ray joblib + MLflow      |
| `02-deep-learning-distribue/`     | Deep learning distribué        | PyTorch/CIFAR-10 + Ray Train/Tune + S3  |

Prérequis : cluster Ray déployé et `port-forward` actif (voir `03-ray-cluster/`),
MLflow déployé (voir `01-mlflow/`).
