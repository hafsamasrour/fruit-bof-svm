"""J18-J19 : histogramme moyen par classe (train) + classes les plus proches."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SIZES = ["100x100", "200x200"]
K_VALUES = [50, 100, 200]


def main():
    df = pd.read_csv("data/processed/split.csv")
    names = df.drop_duplicates("label_id").sort_values("label_id")["label"].tolist()
    rows = []
    for size in SIZES:
        for k in K_VALUES:
            d = np.load(f"results/hist_k{k}_{size}.npz")
            X, y = d["X_train"], d["y_train"]
            means = np.array([X[y == c].mean(axis=0) for c in range(len(names))])

            fig, axes = plt.subplots(4, 3, figsize=(14, 10), sharey=True)
            for c, ax in enumerate(axes.ravel()[:len(names)]):
                ax.bar(range(k), means[c], color="black")
                ax.set_title(names[c], fontsize=9)
            fig.suptitle(f"Histogramme moyen par classe - {size}, K={k}")
            fig.tight_layout()
            out = f"results/hist_mean_k{k}_{size}.png"
            fig.savefig(out, dpi=120)
            plt.close(fig)

            # similarite cosinus entre classes
            n = means / np.linalg.norm(means, axis=1, keepdims=True)
            S = n @ n.T
            pairs = [(S[i, j], names[i], names[j])
                     for i in range(len(names)) for j in range(i + 1, len(names))]
            pairs.sort(reverse=True)
            print(f"\n{size} K={k} -> {out}")
            for s, a, b in pairs[:3]:
                print(f"  proches : {a} / {b} (similarite {s:.3f})")
                rows.append({"size": size, "K": k, "classe_a": a, "classe_b": b,
                             "similarite": round(float(s), 4)})
    pd.DataFrame(rows).to_csv("results/hist_class_similarity.csv", index=False)
    print("\nSauvegarde : results/hist_class_similarity.csv")


if __name__ == "__main__":
    main()
