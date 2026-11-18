"""Copie une sélection de classes de Fruits-360 vers data/raw/Training et data/raw/Test.

Exemples :
  python src/select_classes.py --source "C:/Users/hp/Downloads/Fruit-Images-Dataset-master" --list
  python src/select_classes.py --source "C:/Users/hp/Downloads/Fruit-Images-Dataset-master" \
      --classes "Banana,Orange,Lemon,Strawberry,Kiwi,Tomato 1,Cherry 1,Pineapple,Avocado,Pear"

--source : dossier qui contient Training/ et Test/ (cherché aussi dans ses sous-dossiers).
Les noms de classes sont ceux des dossiers (voir --list) ; les espaces sont conservés.
"""
import argparse
import shutil
from pathlib import Path


def find_root(source):
    source = Path(source)
    for cand in [source, *source.rglob("*")]:
        if cand.is_dir() and (cand / "Training").is_dir() and (cand / "Test").is_dir():
            return cand
    raise SystemExit(f"Training/ et Test/ introuvables dans {source}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--source", required=True)
    p.add_argument("--dest", default="data/raw")
    p.add_argument("--classes", default="", help="noms séparés par des virgules")
    p.add_argument("--list", action="store_true", help="afficher les classes disponibles et quitter")
    a = p.parse_args()

    root = find_root(a.source)
    available = sorted(d.name for d in (root / "Training").iterdir() if d.is_dir())

    if a.list or not a.classes:
        print(f"{len(available)} classes disponibles :")
        for c in available:
            n = len(list((root / "Training" / c).glob("*")))
            print(f"  {c}  ({n} images train)")
        return

    wanted = [c.strip() for c in a.classes.split(",") if c.strip()]
    missing = [c for c in wanted if c not in available]
    if missing:
        raise SystemExit(f"Classes inconnues : {missing}. Utilisez --list pour voir les noms exacts.")

    for c in wanted:
        for folder in ("Training", "Test"):
            dst = Path(a.dest) / folder / c
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(root / folder / c, dst)
        print(f"copié : {c}")
    print(f"{len(wanted)} classes copiées dans {a.dest}/Training et {a.dest}/Test")


if __name__ == "__main__":
    main()
