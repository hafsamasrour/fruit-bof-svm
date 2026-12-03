"""Module 4 : histogrammes Bag-of-Features (sortie : results/hist_k<K>_<taille>.npz)."""
import pickle
import joblib
import numpy as np
import pandas as pd

SIZES = ["100x100", "200x200"]
K_VALUES = [50, 100, 200]


def histogram(descriptors, model, k):
    """Histogramme normalise (somme = 1). Image sans point -> zeros."""
    if descriptors is None or len(descriptors) == 0:
        return np.zeros(k, dtype=np.float32)
    words = model.predict(np.asarray(descriptors, dtype=np.float32))
    h = np.bincount(words, minlength=k).astype(np.float32)
    return h / h.sum()


def main():
    df = pd.read_csv("data/processed/split.csv")
    for size in SIZES:
        desc = pickle.load(open(f"results/sift_{size}.pkl", "rb"))
        for k in K_VALUES:
            model = joblib.load(f"models/vocabulary_{size}_k{k}.joblib")
            H = np.array([histogram(desc[p], model, k) for p in df["path"]])
            tr = (df["split"] == "train").to_numpy()
            te = (df["split"] == "test").to_numpy()
            y = df["label_id"].to_numpy()
            out = f"results/hist_k{k}_{size}.npz"
            np.savez(out, X_train=H[tr], y_train=y[tr], X_test=H[te], y_test=y[te])
            vides = int((H.sum(axis=1) == 0).sum())
            print(f"{out} : train={tr.sum()} test={te.sum()} "
                  f"images sans point={vides} somme moyenne={H.sum(axis=1).mean():.3f}")


if __name__ == "__main__":
    main()
