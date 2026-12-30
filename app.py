"""Interface : classification d'images de fruits (Bag-of-Features + SVM)."""
import cv2
import joblib
import numpy as np
import streamlit as st

SIZE, K = 200, 200

st.set_page_config(page_title="Classification de fruits", page_icon="🍓", layout="centered")

# ---------- Style ----------
st.markdown("""
<style>
.bandeau {background: linear-gradient(135deg, #1F5C4A, #3E8E6E); border-radius: 18px;
          padding: 28px; text-align: center; margin-bottom: 20px;}
.bandeau h1 {color: #FFFFFF; margin: 0; font-size: 2rem;}
.bandeau p {color: #E3F2EA; margin: 8px 0 0 0;}
.resultat {background: #FFF4E8; border: 2px solid #E07A1F; border-radius: 18px;
           padding: 20px; text-align: center; margin: 18px 0;}
.resultat .fruit {color: #1F5C4A; font-size: 2.4rem; font-weight: 800;}
.resultat .info {color: #6B4A2B;}
.ligne {display: flex; align-items: center; gap: 10px; margin: 6px 0;}
.nom {width: 110px;}
.piste {flex: 1; background: rgba(128,128,128,0.2); border-radius: 8px; height: 14px;}
.barre {background: #E07A1F; border-radius: 8px; height: 14px;}
.valeur {width: 60px; text-align: right;}
</style>
<div class="bandeau">
  <h1>🍓 Classification de fruits 🍊</h1>
  <p>SIFT · Bag-of-Features · SVM</p>
</div>
""", unsafe_allow_html=True)


@st.cache_resource
def load_models():
    kmeans = joblib.load(f"models/vocabulary_{SIZE}x{SIZE}_k{K}.joblib")
    saved = joblib.load("models/svm_final.joblib")
    return kmeans, saved["svm"], saved["classes"]


kmeans, svm, classes = load_models()
sift = cv2.SIFT_create(nfeatures=0, contrastThreshold=0.04)

file = st.file_uploader("Choisis une image de fruit", type=["jpg", "jpeg", "png", "bmp"])

if file is None:
    st.info("Charge une image pour lancer la prédiction.")
    st.stop()

data = np.frombuffer(file.getvalue(), np.uint8)
img = cv2.imdecode(data, cv2.IMREAD_GRAYSCALE)
if img is None:
    st.error("Image illisible.")
    st.stop()

# meme pretraitement que le projet : gris + resize INTER_AREA
img = cv2.resize(img, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
kps, desc = sift.detectAndCompute(img, None)

if desc is None or len(desc) == 0:
    st.warning("Aucun point SIFT détecté : prédiction impossible.")
    st.stop()

words = kmeans.predict(desc.astype(np.float32))
hist = np.bincount(words, minlength=K).astype(np.float32)
hist /= hist.sum()

proba = svm.predict_proba(hist.reshape(1, -1))[0]
best = int(svm.predict(hist.reshape(1, -1))[0])

# ---------- Affichage ----------
st.markdown(f"""
<div class="resultat">
  <div class="info">Fruit prédit</div>
  <div class="fruit">{classes[best]}</div>
  <div class="info">Confiance estimée : {proba[best] * 100:.1f} %</div>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)
col1.image(img, caption="Image prétraitée (niveaux de gris)", width=300)
vis = cv2.drawKeypoints(img, kps, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
col2.image(vis, caption=f"{len(kps)} points SIFT", channels="BGR", width=300)

st.subheader("Les 5 classes les plus probables")
lignes = ""
for i in np.argsort(proba)[::-1][:5]:
    p = proba[i] * 100
    lignes += (f'<div class="ligne"><div class="nom">{classes[i]}</div>'
               f'<div class="piste"><div class="barre" style="width:{p:.1f}%"></div></div>'
               f'<div class="valeur">{p:.1f} %</div></div>')
st.markdown(lignes, unsafe_allow_html=True)
