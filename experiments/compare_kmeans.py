
from pathlib import Path
import time

import pandas as pd

from src.visual_vocabulary import (
    load_training_descriptors,
    train_kmeans,
    save_vocabulary
)


def run_experiments():

    split_csv = Path("data/processed/split.csv")
    results_dir = Path("results")
    models_dir = Path("models")

    models_dir.mkdir(exist_ok=True)

    sizes = ["100x100", "200x200"]
    k_values = [50, 100, 200]

    results = []

    for size in sizes:

        print("\n" + "=" * 50)
        print(f"RÉSOLUTION : {size}")
        print("=" * 50)

        pkl_path = results_dir / f"sift_{size}.pkl"

        if not pkl_path.exists():
            raise FileNotFoundError(pkl_path)

        X = load_training_descriptors(
            pkl_path,
            split_csv
        )

        for k in k_values:

            print(f"\nEntraînement K-Means : K={k}")

            start = time.perf_counter()

            model = train_kmeans(X, k)

            duration = time.perf_counter() - start

            model_path = (
                models_dir /
                f"vocabulary_{size}_k{k}.joblib"
            )

            save_vocabulary(model, model_path)

            results.append({
                "resolution": size,
                "K": k,
                "inertia": model.inertia_,
                "iterations": model.n_iter_,
                "training_time_s": round(duration, 3),
                "n_descriptors": len(X)
            })

            print("Inertie :", model.inertia_)
            print("Itérations :", model.n_iter_)
            print("Temps :", round(duration, 3), "s")

    df = pd.DataFrame(results)

    output_csv = results_dir / "kmeans_comparison.csv"

    df.to_csv(output_csv, index=False)

    print("\nRÉSULTATS FINAUX")
    print(df.to_string(index=False))

    print(f"\nRésultats sauvegardés : {output_csv}")


if __name__ == "__main__":
    run_experiments()
