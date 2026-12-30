"""Entraine le SVM final (200x200, K=200, RBF) et le sauvegarde pour l'interface."""
import joblib
import numpy as np
import pandas as pd
from sklearn.svm import SVC

d = np.load("results/hist_k200_200x200.npz")
df = pd.read_csv("data/processed/split.csv")
names = df.drop_duplicates("label_id").sort_values("label_id")["label"].tolist()

svm = SVC(kernel="rbf", C=10, probability=True, random_state=42)
svm.fit(d["X_train"], d["y_train"])
print("Accuracy test :", round(svm.score(d["X_test"], d["y_test"]), 4))

joblib.dump({"svm": svm, "classes": names}, "models/svm_final.joblib")
print("Sauvegarde : models/svm_final.joblib", names)
