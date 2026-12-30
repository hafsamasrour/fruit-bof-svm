# Classification d'images de fruits - Bag-of-Features et SVM

Projet d'équipe (5 personnes) : classification d'images de fruits avec SIFT, K-Means (vocabulaire visuel), histogrammes Bag-of-Features et SVM.

## Organisation du dépôt

```
fruit-bof-svm/
├── data/
│   ├── raw/              # dataset brut (NON versionné), un dossier par classe
│   └── processed/        # images prétraitées (NON versionné)
│       ├── 100x100/<classe>/*.png
│       ├── 200x200/<classe>/*.png
│       └── split.csv     # liste train/test (versionné, voir docs/FORMATS.md)
├── src/
│   ├── prepare_dataset.py   # Module 1 : dataset et prétraitement
│   ├── sift_extraction.py   # Module 2 (Personne 2)
│   ├── visual_vocabulary.py # Module 3 (Personne 3)
│   ├── bof_histograms.py    # Module 4 (Personne 4)
│   ├── module5_svm.py       # Module 5 (Personne 5)
├── results/              # figures, tableaux, modèles
├── report/               # sections du rapport
├── docs/FORMATS.md       # formats de fichiers échangés entre modules
├── requirements.txt
└── README.md
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Module 1 : dataset et prétraitement

Dataset retenu : **Fruits-360** (https://github.com/Horea94/Fruit-Images-Dataset), 12 classes, découpage officiel `Training`/`Test`.

1. Télécharger Fruits-360 (le zip fait environ 0,8 Go) et l'extraire.
2. Copier les 12 classes retenues dans `data/raw/Training` et `data/raw/Test` :

```bash
python src/select_classes.py --source "<chemin du dataset extrait>" --classes "Banana,Orange,Lemon,Strawberry,Kiwi,Pineapple,Pomegranate,Watermelon,Eggplant,Raspberry,Blueberry,Cherry 1"
```

3. Prétraiter (images 100x100 et 200x200 en niveaux de gris, `split.csv`) :

```bash
python src/prepare_dataset.py --raw data/raw --out data/processed --official-split
```

Le résultat est identique pour tout le monde (`data/processed/split.csv` est versionné). Sans `--official-split`, le script fait un split aléatoire stratifié (`--test-size 0.2 --seed 42`) sur un dossier `data/raw/<classe>/`.

Le script :
- compte les images par classe (`results/class_counts.csv` + `results/class_counts.png`),
- redimensionne en 100x100 et 200x200, convertit en niveaux de gris,
- fait un split train/test stratifié (`data/processed/split.csv`),
- produit une grille d'exemples (`results/sample_grid.png`).

Options utiles : `--max-per-class 200` (limiter le nombre d'images par classe), `--steps count,preprocess,split,grid` (n'exécuter que certaines étapes).

## Module 2 : extraction SIFT

Prérequis : Module 1 terminé (`data/processed/split.csv` et les images 100x100 / 200x200).

```bash
python src/sift_extraction.py --processed data/processed --results results
```

Le script :
- extrait les descripteurs SIFT (128 valeurs) de toutes les images train et test, pour 100x100 et 200x200 (`results/sift_<taille>.pkl`, format dans `docs/FORMATS.md`),
- gère les images sans point détecté (tableau vide de forme `(0, 128)`),
- visualise les points sur une image de plusieurs classes (`results/sift_keypoints_examples.png`),
- compare 100x100 et 200x200 : points par image, images sans point, temps d'extraction (`results/sift_comparison.csv` + figures).

Options : `--steps extract,visualize,compare`, `--max-keypoints N` (limiter les points par image si la mémoire est limitée), `--contrast-threshold 0.02` (plus de points sur les fruits lisses).

## Workflow Git

- Branche `main` protégée : on travaille sur une branche par module (`module1-dataset`, `module2-sift`, ...).
- On ouvre une Pull Request à chaque livrable, relue par la personne suivante.
- Ne jamais committer les images ni les gros fichiers (`.npy`, `.pkl`) : voir `.gitignore`.

## Équipe

| Module | Responsable |
|--------|-------------|
| Dataset et prétraitement | Personne 1 |
| Extraction SIFT | Personne 2 |
| Vocabulaire visuel (K-Means) | Personne 3 |
| Histogrammes Bag-of-Features | Personne 4 |
| SVM et évaluation | Personne 5 |

## Module 3 : vocabulaire visuel (K-Means)

Prérequis : `results/sift_100x100.pkl` et `results/sift_200x200.pkl` (Module 2).

```bash
python -m experiments.compare_kmeans
```

Entraîne K-Means avec K = 50, 100 et 200 sur les descripteurs du train (100x100 et 200x200) : `models/vocabulary_<taille>_k<K>.joblib` et `results/kmeans_comparison.csv` (inertie, itérations, temps). Durée : environ 2 heures.

## Module 4 : histogrammes Bag-of-Features

Prérequis : Modules 2 et 3.

```bash
python -m src.bof_histograms
python -m src.mean_histograms
```

- `bof_histograms.py` : histogramme normalisé (somme = 1) de chaque image, pour les 6 combinaisons taille x K : `results/hist_k<K>_<taille>.npz` (clés `X_train`, `y_train`, `X_test`, `y_test`).
- `mean_histograms.py` : histogramme moyen de chaque classe (`results/hist_mean_k<K>_<taille>.png`) et similarité entre classes (`results/hist_class_similarity.csv`).

## Module 5 : SVM et évaluation

Prérequis : Module 4. À lancer depuis la racine du dépôt.

```bash
python src/module5_svm.py
```

Choisit le noyau et C par validation croisée (GridSearchCV, cv = 5, train seulement), puis évalue une seule fois sur le test : `results/svm_comparaison.csv`, `results/svm_meilleurs_params.txt` (rapport de classification) et `results/svm_matrice_confusion.png`.

Meilleure configuration : K = 200, images 200x200, noyau RBF, C = 10 (accuracy test : 0,9561).

## Interface de démonstration (simulation)

Charge une image de fruit et affiche la classe prédite (SIFT, vocabulaire K-Means, histogramme, SVM).

```bash
python -m src.train_final_svm     # entraîne et sauvegarde models/svm_final.joblib (RBF, C = 10)
streamlit run app.py              # ouvre http://localhost:8501
```

Prérequis : `models/vocabulary_200x200_k200.joblib` (Module 3) et `results/hist_k200_200x200.npz` (Module 4).
