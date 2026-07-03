import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GridSearchCV
from ray.util.joblib import register_ray
import joblib
import ray
import os

# Connexion au cluster Ray (assurez-vous que le cluster est accessible)
ray.init(address="auto")

# Chargement des données
credit_card_data = pd.read_csv(
    "https://lead-program-assets.s3.eu-west-3.amazonaws.com/M01-Distributed_machine_learning/datasets/creditcard.csv"
)

X_train = credit_card_data.drop(columns=["Class"])
y_train = credit_card_data["Class"]

# Définition de la Pipeline
model = Pipeline(
    steps=[
        ("standard_scaler", StandardScaler()),
        ("classifier", RandomForestClassifier()),
    ],
    verbose=True,
)

# Espace des hyperparamètres (réduit pour un test rapide)
param_space = {
    "classifier__n_estimators": [10],
    "classifier__max_depth": [3],
    "classifier__min_samples_split": [2],
}

# Configuration de la recherche par grille
grid_search = GridSearchCV(
    model, param_grid=param_space, n_jobs=-1, cv=5, verbose=2, refit=True
)

# --- PARTIE DISTRIBUTION AVEC RAY ---
# On enregistre le backend Ray pour joblib
register_ray()

# On exécute le fit à l'intérieur du context manager de Ray
with joblib.parallel_backend("ray"):
    grid_search.fit(X_train, y_train)

# Affichage des résultats
print(f"Meilleur score : {grid_search.best_score_}")
print(f"Meilleurs paramètres : {grid_search.best_params_}")

# Test final sur le set d'entraînement
print(f"Score final sur train : {grid_search.score(X_train, y_train)}")
