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
│   └── svm_evaluation.py    # Module 5 (Personne 5)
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

1. Placer le dataset dans `data/raw/<classe>/image.jpg` (ex. Fruits-360 ou Fruit Recognition de Kaggle).
2. Lancer :

```bash
python src/prepare_dataset.py --raw data/raw --out data/processed --test-size 0.2 --seed 42
```

Le script :
- compte les images par classe (`results/class_counts.csv` + `results/class_counts.png`),
- redimensionne en 100x100 et 200x200, convertit en niveaux de gris,
- fait un split train/test stratifié (`data/processed/split.csv`),
- produit une grille d'exemples (`results/sample_grid.png`).

Options utiles : `--max-per-class 200` (limiter le nombre d'images par classe), `--steps count,preprocess,split,grid` (n'exécuter que certaines étapes).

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
