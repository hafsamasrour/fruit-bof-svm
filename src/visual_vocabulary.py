
"""
Module 3 : construction du vocabulaire visuel avec K-Means.

Entrées :
    results/sift_100x100.pkl
    results/sift_200x200.pkl
    data/processed/split.csv

Sorties :
    models/vocabulary_<taille>_k<K>.joblib
"""

import pickle
from pathlib import Path

import numpy as np
import pandas as pd
import joblib

from sklearn.cluster import KMeans


def load_training_descriptors(pkl_path, split_csv):
    """
    Charge les descripteurs SIFT des images train uniquement.
    """

    # Charger les descripteurs produits par P2
    with open(pkl_path, "rb") as f:
        descriptors_dict = pickle.load(f)

    # Charger les informations du dataset
    df = pd.read_csv(split_csv)

    # Vérifier les colonnes nécessaires
    required_columns = {"path", "split"}

    if not required_columns.issubset(df.columns):
        raise ValueError("Colonnes path/split manquantes.")

    # Sélectionner les chemins des images train
    train_paths = set(
        df.loc[df["split"] == "train", "path"]
    )

    all_descriptors = []

    for image_path in train_paths:

        if image_path not in descriptors_dict:
            raise ValueError(
                f"Descripteurs manquants : {image_path}"
            )

        desc = descriptors_dict[image_path]

        if desc is None or len(desc) == 0:
            continue

        desc = np.asarray(desc, dtype=np.float32)

        if desc.ndim != 2 or desc.shape[1] != 128:
            raise ValueError(
                f"Format SIFT invalide : {image_path}"
            )

        if not np.isfinite(desc).all():
            raise ValueError(
                f"Valeurs non finies : {image_path}"
            )

        all_descriptors.append(desc)

    if not all_descriptors:
        raise ValueError("Aucun descripteur SIFT train.")

    X = np.vstack(all_descriptors)

    print(f"Images train : {len(train_paths)}")
    print(f"Descripteurs : {len(X)}")
    print(f"Dimensions : {X.shape}")

    return X


def train_kmeans(X, k):
    """
    Apprend un vocabulaire visuel de K mots.
    """

    if k <= 0:
        raise ValueError("K doit être positif.")

    if len(X) < k:
        raise ValueError(
            f"Impossible : {len(X)} descripteurs pour K={k}"
        )

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10,
        max_iter=300
    )

    model.fit(X)

    return model


def save_vocabulary(model, output_path):
    """
    Sauvegarde le modèle K-Means.
    """

    output_path = Path(output_path)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(model, output_path)

    print(f"Modèle sauvegardé : {output_path}")


def load_vocabulary(model_path):
    """
    Recharge un vocabulaire déjà entraîné.
    """

    return joblib.load(model_path)
