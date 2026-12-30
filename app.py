"""Interface : classification d'images de fruits (Bag-of-Features + SVM)."""
import cv2
import joblib
import numpy as np
import pandas as pd
import streamlit as st

SIZE, K = 200, 200

st.set_page_config(page_title="Classification de fruits", layout="centered")


@st.cache_resource
def load_models():
    kmeans = joblib.load(f"models/vocabulary_{SIZE}x{SIZE}_k{K}.joblib")
    saved = joblib.load("models/svm_final.joblib")
    return kmeans, saved["svm"], saved["classes"]


kmeans, svm, classes = load_models()
sift = cv2.SIFT_create(nfeatures=0, contrastThreshold=0.04)

st.title("Classification d'images de fruits")
st.caption("Bag-of-Features (SIFT + K-Means) et SVM")

file = st.file_uploader("Choisis une image de fruit", type=["jpg", "jpeg", "png", "bmp"])

if file is not None:
    data = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_GRAYSCALE)
    if img is None:
        st.error("Image illisible.")
        st.stop()

    # meme pretraitement que le projet : gris + resize INTER_AREA
    img = cv2.resize(img, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    kps, desc = sift.detectAndCompute(img, None)

    col1, col2 = st.columns(2)
    col1.image(img, caption=f"Image pretraitee ({SIZE}x{SIZE}, gris)")
    vis = cv2.drawKeypoints(img, kps, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
    col2.image(vis, caption=f"{len(kps)} points SIFT", channels="BGR")

    if desc is None or len(desc) == 0:
        st.warning("Aucun point SIFT detecte : prediction impossible.")
        st.stop()

    words = kmeans.predict(desc.astype(np.float32))
    hist = np.bincount(words, minlength=K).astype(np.float32)
    hist /= hist.sum()

    proba = svm.predict_proba(hist.reshape(1, -1))[0]
    best = int(svm.predict(hist.reshape(1, -1))[0])
    st.success(f"Fruit predit : {classes[best]}  ({proba[best] * 100:.1f} %)")

    top = pd.Series(proba, index=classes).sort_values(ascending=False)
    st.subheader("Probabilites par classe")
    st.bar_chart(top)
