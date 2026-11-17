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

## Module 2 -> Module 3 (descripteurs SIFT) - à compléter par la Personne 2

- Proposition : un fichier `results/sift_<taille>.pkl` contenant un dict `{path: ndarray (n_points, 128)}`.

## Module 3 -> Module 4 (K-Means) - à compléter par la Personne 3

- Proposition : `results/kmeans_k<K>.pkl` (modèle scikit-learn via joblib/pickle).

## Module 4 -> Module 5 (histogrammes) - à compléter par la Personne 4

- Proposition : `results/hist_k<K>_<taille>.npz` avec `X_train, y_train, X_test, y_test`.
