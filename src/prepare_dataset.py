"""Module 1 : dataset et prétraitement.

Étapes (voir --steps) :
  count       compte les images par classe -> results/class_counts.csv/.png
  preprocess  redimensionne (100x100, 200x200) + niveaux de gris -> data/processed/<taille>/<classe>/*.png
  split       split train/test stratifié -> data/processed/split.csv
  grid        grille d'exemples -> results/sample_grid.png

Exemple :
  python src/prepare_dataset.py --raw data/raw --out data/processed --test-size 0.2 --seed 42
"""
import argparse
import random
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.model_selection import train_test_split

try:
    from tqdm import tqdm
except ImportError:  # tqdm est optionnel
    def tqdm(it, **kwargs):
        return it

EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
SIZES = (100, 200)
ALL_STEPS = ["count", "preprocess", "split", "grid"]


def list_images(raw_dir, max_per_class=None, seed=42):
    """Retourne un DataFrame (class, src) trié, un dossier de raw_dir = une classe."""
    rng = random.Random(seed)
    rows = []
    classes = sorted(d.name for d in Path(raw_dir).iterdir() if d.is_dir())
    if not classes:
        raise SystemExit(f"Aucun dossier de classe dans {raw_dir}")
    for cls in classes:
        files = sorted(p for p in (Path(raw_dir) / cls).rglob("*") if p.suffix.lower() in EXTS)
        if max_per_class and len(files) > max_per_class:
            files = sorted(rng.sample(files, max_per_class))
        rows += [{"class": cls, "src": str(p)} for p in files]
    return pd.DataFrame(rows)


def list_images_official(raw_dir, max_per_class=None, seed=42):
    """Découpage officiel (Fruits-360) : raw_dir/Training/<classe> et raw_dir/Test/<classe>."""
    parts = []
    for folder, split in (("Training", "train"), ("Test", "test")):
        d = Path(raw_dir) / folder
        if not d.is_dir():
            raise SystemExit(f"Dossier introuvable : {d} (attendu avec --official-split)")
        part = list_images(d, max_per_class, seed)
        part["split"] = split
        parts.append(part)
    df = pd.concat(parts, ignore_index=True).sort_values(["class", "split", "src"], ignore_index=True)
    return df


def add_names(df):
    """Nom de fichier de sortie unique et stable : <classe>/<classe>_<index>.png"""
    df = df.copy()
    df["idx"] = df.groupby("class").cumcount()
    df["path"] = df.apply(lambda r: f"{r['class']}/{r['class']}_{r['idx']:05d}.png", axis=1)
    return df


def step_count(df, results_dir):
    counts = df.groupby("class").size().rename("n_images").reset_index()
    counts.to_csv(results_dir / "class_counts.csv", index=False)
    plt.figure(figsize=(max(6, 0.35 * len(counts)), 4))
    plt.bar(counts["class"], counts["n_images"])
    plt.xticks(rotation=90, fontsize=7)
    plt.ylabel("Nombre d'images")
    plt.title("Nombre d'images par classe")
    plt.tight_layout()
    plt.savefig(results_dir / "class_counts.png", dpi=150)
    plt.close()
    ratio = counts.n_images.max() / counts.n_images.min()
    print(f"[count] {len(counts)} classes, {len(df)} images, "
          f"min={counts.n_images.min()} max={counts.n_images.max()} (déséquilibre x{ratio:.2f})")


def step_preprocess(df, out_dir):
    for size in SIZES:
        for _, r in tqdm(df.iterrows(), total=len(df), desc=f"{size}x{size}"):
            dst = out_dir / f"{size}x{size}" / r["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            img = cv2.imread(r["src"], cv2.IMREAD_GRAYSCALE)  # niveaux de gris, uint8
            if img is None:
                print(f"  image illisible ignorée : {r['src']}")
                continue
            img = cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA)
            cv2.imwrite(str(dst), img)
    print("[preprocess] terminé (PNG uint8 ; normalisation /255 au chargement)")


def step_split(df, out_dir, test_size, seed):
    classes = sorted(df["class"].unique())
    label_id = {c: i for i, c in enumerate(classes)}
    if "split" in df.columns:  # découpage officiel fourni
        train_idx = df.index[df["split"] == "train"]
        test_idx = df.index[df["split"] == "test"]
    else:
        train_idx, test_idx = train_test_split(
            df.index, test_size=test_size, random_state=seed, stratify=df["class"]
        )
    out = df[["path", "class"]].rename(columns={"class": "label"}).copy()
    out["label_id"] = df["class"].map(label_id)
    out["split"] = "train"
    out.loc[test_idx, "split"] = "test"
    out_dir.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_dir / "split.csv", index=False)
    print(f"[split] train={len(train_idx)} test={len(test_idx)} -> {out_dir / 'split.csv'}")


def step_grid(df, results_dir, seed, per_class=4, max_classes=12):
    rng = random.Random(seed)
    classes = sorted(df["class"].unique())
    if len(classes) > max_classes:
        classes = sorted(rng.sample(classes, max_classes))
    fig, axes = plt.subplots(len(classes), per_class, figsize=(2 * per_class, 2 * len(classes)),
                             squeeze=False)
    for i, cls in enumerate(classes):
        srcs = df[df["class"] == cls]["src"].tolist()
        picks = rng.sample(srcs, min(per_class, len(srcs)))
        for j in range(per_class):
            ax = axes[i][j]
            ax.axis("off")
            if j < len(picks):
                img = cv2.cvtColor(cv2.imread(picks[j]), cv2.COLOR_BGR2RGB)
                ax.imshow(img)
            if j == 0:
                ax.set_title(cls, fontsize=8, loc="left")
    plt.tight_layout()
    plt.savefig(results_dir / "sample_grid.png", dpi=120)
    plt.close()
    print(f"[grid] {results_dir / 'sample_grid.png'}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--raw", default="data/raw")
    p.add_argument("--out", default="data/processed")
    p.add_argument("--results", default="results")
    p.add_argument("--test-size", type=float, default=0.2)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--max-per-class", type=int, default=None)
    p.add_argument("--official-split", action="store_true",
                   help="utiliser raw/Training et raw/Test (découpage officiel) au lieu d'un split aléatoire")
    p.add_argument("--steps", default=",".join(ALL_STEPS))
    a = p.parse_args()

    steps = [s.strip() for s in a.steps.split(",")]
    bad = set(steps) - set(ALL_STEPS)
    if bad:
        raise SystemExit(f"étapes inconnues : {bad}")

    out_dir, results_dir = Path(a.out), Path(a.results)
    results_dir.mkdir(parents=True, exist_ok=True)

    lister = list_images_official if a.official_split else list_images
    df = add_names(lister(a.raw, a.max_per_class, a.seed))
    if "count" in steps:
        step_count(df, results_dir)
    if "preprocess" in steps:
        step_preprocess(df, out_dir)
    if "split" in steps:
        step_split(df, out_dir, a.test_size, a.seed)
    if "grid" in steps:
        step_grid(df, results_dir, a.seed)


if __name__ == "__main__":
    main()
