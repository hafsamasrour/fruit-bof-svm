# Formats de fichiers échangés (à valider en équipe au jour 1)

## Module 1 -> Module 2 (images prétraitées)

- Images : `data/processed/<taille>/<classe>/<nom>.png`, avec `<taille>` = `100x100` ou `200x200`.
- Niveaux de gris, `uint8` (0-255). SIFT d'OpenCV exige du `uint8` : la normalisation en [0, 1] se fait au chargement si besoin (`img.astype("float32") / 255`), pas dans le fichier.
- Liste train/test : `data/processed/split.csv`, colonnes :

| colonne | exemple | description |
|---------|---------|-------------|
| `path` | `apple/img_001.png` | chemin relatif au dossier de taille |
| `label` | `apple` | nom de la classe |
| `label_id` | `0` | indice entier de la classe (ordre alphabétique) |
| `split` | `train` | `train` ou `test` |

- Le split est identique pour 100x100 et 200x200 (même `path`).
- Chargement type :

```python
import pandas as pd, cv2
df = pd.read_csv("data/processed/split.csv")
train = df[df.split == "train"]
img = cv2.imread(f"data/processed/100x100/{train.iloc[0].path}", cv2.IMREAD_GRAYSCALE)
```

## Module 2 -> Module 3 (descripteurs SIFT)

- Fichiers : `results/sift_100x100.pkl` et `results/sift_200x200.pkl` (non versionnés : `.pkl` est dans `.gitignore`, à régénérer avec `python src/sift_extraction.py` ou à partager par Drive).
- Contenu : un `dict` `{path: ndarray float32 de forme (n_points, 128)}`, avec `path` = colonne `path` de `split.csv` (ex. `Banana/Banana_00012.png`). Toutes les images de `split.csv` (train et test) sont présentes.
- Une image sans aucun point détecté a un tableau de forme `(0, 128)` (la clé existe toujours). Le Module 3 doit tolérer ces tableaux vides ; le Module 4 donnera un histogramme nul à ces images.
- Chargement type (Module 3 : descripteurs d'entraînement uniquement) :

```python
import pickle, numpy as np, pandas as pd
desc = pickle.load(open("results/sift_100x100.pkl", "rb"))
df = pd.read_csv("data/processed/split.csv")
train_paths = df[df.split == "train"].path
X = np.vstack([desc[p] for p in train_paths if len(desc[p])])
```

- Statistiques par image : `results/sift_stats_<taille>.csv` (colonnes `path`, `label`, `split`, `n_keypoints`, `time_s`).

## Module 3 -> Module 4 (K-Means) - à compléter par la Personne 3

- Proposition : `results/kmeans_k<K>.pkl` (modèle scikit-learn via joblib/pickle).

## Module 4 -> Module 5 (histogrammes) - à compléter par la Personne 4

- Proposition : `results/hist_k<K>_<taille>.npz` avec `X_train, y_train, X_test, y_test`.
