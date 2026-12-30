"""
Module 5 : SVM et évaluation
Projet : Classification d'images de fruits avec Bag-of-Features et SVM

Lancer depuis la racine du dépôt :  python module5_svm.py
Sorties dans results/ :
  - svm_comparaison.csv        (score CV de chaque noyau x C x fichier)
  - svm_meilleurs_params.txt   (meilleurs paramètres + rapport de classification)
  - svm_matrice_confusion.png  (matrice de confusion sur le test)
"""
import os
import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.svm import SVC
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, ConfusionMatrixDisplay)

K_VALUES = [50, 100, 200]
SIZES = ["100x100", "200x200"]
PARAM_GRID = {"kernel": ["linear", "rbf", "poly"], "C": [0.1, 1, 10, 100]}
os.makedirs("results", exist_ok=True)

# --- Noms des classes (module 1) ---
df = pd.read_csv("data/processed/split.csv")
names = df.drop_duplicates("label_id").sort_values("label_id")["label"].tolist()

# --- Partie A : comparaison noyaux x C sur les 6 fichiers (CV sur le train seulement) ---
rows = []
best_overall = None  # (score_cv, fichier, grid)
for K in K_VALUES:
    for size in SIZES:
        path = f"results/hist_k{K}_{size}.npz"
        d = np.load(path)
        X_train, y_train = d["X_train"], d["y_train"]
        t0 = time.time()
        grid = GridSearchCV(SVC(), PARAM_GRID, cv=5, n_jobs=-1)
        grid.fit(X_train, y_train)
        print(f"K={K} {size} : meilleur={grid.best_params_} "
              f"CV={grid.best_score_:.4f} ({time.time()-t0:.0f}s)")
        res = grid.cv_results_
        for i in range(len(res["params"])):
            rows.append({"K": K, "taille": size,
                         "noyau": res["params"][i]["kernel"],
                         "C": res["params"][i]["C"],
                         "score_cv_moyen": res["mean_test_score"][i],
                         "ecart_type": res["std_test_score"][i]})
        if best_overall is None or grid.best_score_ > best_overall[0]:
            best_overall = (grid.best_score_, K, size, grid)

pd.DataFrame(rows).to_csv("results/svm_comparaison.csv", index=False)

# --- Partie B : évaluation finale sur le test, avec la meilleure config (un seul passage) ---
score_cv, K, size, grid = best_overall
d = np.load(f"results/hist_k{K}_{size}.npz")
X_test, y_test = d["X_test"], d["y_test"]
best = grid.best_estimator_
y_pred = best.predict(X_test)
acc = accuracy_score(y_test, y_pred)
report = classification_report(y_test, y_pred, target_names=names, digits=3)

txt = (f"Meilleure configuration : K={K}, taille={size}\n"
       f"Meilleurs paramètres : {grid.best_params_}\n"
       f"Score CV (train) : {score_cv:.4f}\n"
       f"Accuracy sur le test : {acc:.4f}\n\n{report}")
print("\n" + txt)
with open("results/svm_meilleurs_params.txt", "w", encoding="utf-8") as f:
    f.write(txt)

# --- Matrice de confusion ---
cm = confusion_matrix(y_test, y_pred)
fig, ax = plt.subplots(figsize=(10, 9))
ConfusionMatrixDisplay(cm, display_labels=names).plot(
    ax=ax, xticks_rotation=90, cmap="Blues", colorbar=False)
ax.set_title(f"Matrice de confusion (K={K}, {size}, {grid.best_params_})")
plt.tight_layout()
plt.savefig("results/svm_matrice_confusion.png", dpi=150)

# --- Paires de classes les plus confondues (pour le rapport) ---
off = cm.copy()
np.fill_diagonal(off, 0)
print("\nClasses les plus confondues (vraie -> prédite : nombre) :")
for idx in np.dstack(np.unravel_index(np.argsort(off.ravel())[::-1], off.shape))[0][:5]:
    i, j = idx
    if off[i, j] > 0:
        print(f"  {names[i]} -> {names[j]} : {off[i, j]}")