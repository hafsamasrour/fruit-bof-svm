"""Module 2 : extraction des descripteurs SIFT.

Étapes (voir --steps) :
  extract    descripteurs SIFT de toutes les images de split.csv (train et test), pour 100x100 et 200x200
             -> results/sift_<taille>.pkl  et  results/sift_stats_<taille>.csv
  visualize  points SIFT sur quelques images de classes différentes -> results/sift_keypoints_examples.png
  compare    comparaison 100x100 / 200x200 (nombre de points, temps) -> results/sift_comparison.csv + figures

Exemple :
  python src/sift_extraction.py --processed data/processed --results results

Format de sortie (voir docs/FORMATS.md) :
  results/sift_<taille>.pkl = dict {path: ndarray float32 de forme (n_points, 128)}
  - path = colonne `path` de split.csv (ex. "Banana/Banana_00012.png")
  - une image sans aucun point détecté a un tableau de forme (0, 128) : la clé est toujours présente.
"""
import argparse
import pickle
import time
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

try:
    from tqdm import tqdm
except ImportError:  # tqdm est optionnel
    def tqdm(it, **kwargs):
        return it

SIZES = ("100x100", "200x200")
ALL_STEPS = ["extract", "visualize", "compare"]


def make_sift(args):
    return cv2.SIFT_create(nfeatures=args.max_keypoints, contrastThreshold=args.contrast_threshold)


def load_split(processed_dir):
    split_csv = Path(processed_dir) / "split.csv"
    if not split_csv.exists():
        raise SystemExit(f"{split_csv} introuvable : lancez d'abord prepare_dataset.py (Module 1)")
    return pd.read_csv(split_csv)


def read_gray(processed_dir, size, rel_path):
    img = cv2.imread(str(Path(processed_dir) / size / rel_path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise SystemExit(f"Image introuvable ou illisible : {size}/{rel_path}")
    return img


def step_extract(df, args, results_dir):
    for size in SIZES:
        sift = make_sift(args)
        descriptors, rows = {}, []
        t_total = 0.0
        for _, r in tqdm(df.iterrows(), total=len(df), desc=f"SIFT {size}"):
            img = read_gray(args.processed, size, r["path"])
            t0 = time.perf_counter()
            kps, desc = sift.detectAndCompute(img, None)
            dt = time.perf_counter() - t0
            t_total += dt
            if desc is None:  # aucun point détecté : on garde un tableau vide (0, 128)
                desc = np.zeros((0, 128), dtype=np.float32)
            descriptors[r["path"]] = desc.astype(np.float32)
            rows.append({"path": r["path"], "label": r["label"], "split": r["split"],
                         "n_keypoints": len(kps), "time_s": dt})
        with open(results_dir / f"sift_{size}.pkl", "wb") as f:
            pickle.dump(descriptors, f, protocol=pickle.HIGHEST_PROTOCOL)
        stats = pd.DataFrame(rows)
        stats.to_csv(results_dir / f"sift_stats_{size}.csv", index=False)
        n0 = int((stats.n_keypoints == 0).sum())
        print(f"[extract] {size}: {len(stats)} images, {stats.n_keypoints.mean():.1f} points/image "
              f"(médiane {stats.n_keypoints.median():.0f}), {n0} image(s) sans point, "
              f"{t_total:.1f} s de SIFT ({1000 * t_total / len(stats):.2f} ms/image)")


def step_visualize(df, args, results_dir, per_size_classes=6):
    """Une image par classe (6 classes), points SIFT en 100x100 et 200x200 côte à côte."""
    classes = sorted(df["label"].unique())
    step = max(1, len(classes) // per_size_classes)
    chosen = classes[::step][:per_size_classes]
    sift = make_sift(args)
    fig, axes = plt.subplots(len(chosen), 2, figsize=(7, 3.3 * len(chosen)), squeeze=False)
    for i, cls in enumerate(chosen):
        rel = df[(df["label"] == cls) & (df["split"] == "train")].iloc[0]["path"]
        for j, size in enumerate(SIZES):
            img = read_gray(args.processed, size, rel)
            kps = sift.detect(img, None)
            vis = cv2.drawKeypoints(img, kps, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
            ax = axes[i][j]
            ax.imshow(cv2.cvtColor(vis, cv2.COLOR_BGR2RGB))
            ax.set_title(f"{cls} - {size} : {len(kps)} points", fontsize=9)
            ax.axis("off")
    plt.tight_layout()
    out = results_dir / "sift_keypoints_examples.png"
    plt.savefig(out, dpi=130)
    plt.close()
    print(f"[visualize] {out}")


def step_compare(results_dir):
    stats = {}
    for size in SIZES:
        f = results_dir / f"sift_stats_{size}.csv"
        if not f.exists():
            raise SystemExit(f"{f} introuvable : lancez d'abord l'étape extract")
        stats[size] = pd.read_csv(f)

    rows = []
    for size, s in stats.items():
        rows.append({
            "taille": size,
            "images": len(s),
            "points_moyens": round(s.n_keypoints.mean(), 1),
            "points_mediane": s.n_keypoints.median(),
            "points_ecart_type": round(s.n_keypoints.std(), 1),
            "points_min": s.n_keypoints.min(),
            "points_max": s.n_keypoints.max(),
            "images_sans_point": int((s.n_keypoints == 0).sum()),
            "pct_sans_point": round(100 * (s.n_keypoints == 0).mean(), 2),
            "descripteurs_total": int(s.n_keypoints.sum()),
            "temps_total_s": round(s.time_s.sum(), 2),
            "temps_ms_par_image": round(1000 * s.time_s.mean(), 3),
        })
    comp = pd.DataFrame(rows)
    comp.to_csv(results_dir / "sift_comparison.csv", index=False)
    print(comp.T.to_string(header=False))

    # points moyens par classe (fruits lisses vs texturés)
    per_class = pd.DataFrame({size: s.groupby("label").n_keypoints.mean() for size, s in stats.items()})
    per_class.round(1).to_csv(results_dir / "sift_keypoints_per_class.csv")
    ax = per_class.plot(kind="bar", figsize=(9, 4))
    ax.set_ylabel("Points SIFT moyens par image")
    ax.set_title("Points SIFT moyens par classe")
    plt.xticks(rotation=60, ha="right")
    plt.tight_layout()
    plt.savefig(results_dir / "sift_keypoints_per_class.png", dpi=130)
    plt.close()

    # distribution du nombre de points
    plt.figure(figsize=(7, 4))
    top = max(s.n_keypoints.max() for s in stats.values())
    bins = np.linspace(0, max(top, 1), 40)
    for size, s in stats.items():
        plt.hist(s.n_keypoints, bins=bins, alpha=0.6, label=size)
    plt.xlabel("Points SIFT par image")
    plt.ylabel("Nombre d'images")
    plt.legend()
    plt.title("Distribution du nombre de points SIFT")
    plt.tight_layout()
    plt.savefig(results_dir / "sift_keypoints_hist.png", dpi=130)
    plt.close()
    print(f"[compare] tableaux et figures dans {results_dir}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--processed", default="data/processed")
    p.add_argument("--results", default="results")
    p.add_argument("--steps", default=",".join(ALL_STEPS))
    p.add_argument("--max-keypoints", type=int, default=0,
                   help="nombre max de points par image (0 = illimité) ; utile si la mémoire est limitée")
    p.add_argument("--contrast-threshold", type=float, default=0.04,
                   help="seuil de contraste de SIFT (défaut OpenCV 0.04) ; le baisser donne plus de points")
    args = p.parse_args()

    steps = [s.strip() for s in args.steps.split(",")]
    bad = set(steps) - set(ALL_STEPS)
    if bad:
        raise SystemExit(f"étapes inconnues : {bad}")
    results_dir = Path(args.results)
    results_dir.mkdir(parents=True, exist_ok=True)

    df = load_split(args.processed)
    if "extract" in steps:
        step_extract(df, args, results_dir)
    if "visualize" in steps:
        step_visualize(df, args, results_dir)
    if "compare" in steps:
        step_compare(results_dir)


if __name__ == "__main__":
    main()
