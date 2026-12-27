import dlib
import face_recognition_models
import numpy as np
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from sklearn.svm import SVC

from src.database.db import get_students

MATCH_THRESHOLD = 0.6  # max face distance to accept a match


@st.cache_resource
def load_dlib_models():
    detector = dlib.get_frontal_face_detector()
    sp = dlib.shape_predictor(face_recognition_models.pose_predictor_model_location())
    facerec = dlib.face_recognition_model_v1(face_recognition_models.face_recognition_model_location())
    return detector, sp, facerec


def detect_faces(image_np):
    """Returns [(box, 128-d embedding)] for every face found."""
    detector, sp, facerec = load_dlib_models()
    out = []
    for rect in detector(image_np, 1):
        shape = sp(image_np, rect)
        descriptor = facerec.compute_face_descriptor(image_np, shape, 1)
        out.append(((rect.left(), rect.top(), rect.right(), rect.bottom()), np.array(descriptor)))
    return out


def get_face_embeddings(image_np):
    return [emb for _, emb in detect_faces(image_np)]


@st.cache_resource
def get_trained_model(institution_id):
    X, y = [], []
    for s in get_students(institution_id):
        if s.get("face_embedding"):
            X.append(np.array(s["face_embedding"]))
            y.append(s["student_id"])
    if not X:
        return None
    ids = sorted(set(y))
    clf = SVC(kernel="linear", probability=True, class_weight="balanced").fit(X, y) if len(ids) >= 2 else None
    return {"clf": clf, "X": X, "y": y, "ids": ids}


def train_classifier(institution_id):
    get_trained_model.clear()
    return bool(get_trained_model(institution_id))


def _identify(embedding, model):
    pid = int(model["clf"].predict([embedding])[0]) if model["clf"] is not None else int(model["ids"][0])
    dists = [np.linalg.norm(x - embedding) for x, sid in zip(model["X"], model["y"]) if sid == pid]
    return pid if dists and min(dists) <= MATCH_THRESHOLD else None


def scan_photo(image_np, institution_id):
    """[{'box': (l, t, r, b), 'student_id': id or None}] for every face in the photo."""
    model = get_trained_model(institution_id)
    return [{"box": box, "student_id": _identify(emb, model) if model else None} for box, emb in detect_faces(image_np)]


def predict_login(image_np, institution_id):
    """Used for face sign-in. Returns (student_id or None, number_of_faces)."""
    results = scan_photo(image_np, institution_id)
    if len(results) == 1:
        return results[0]["student_id"], 1
    return None, len(results)


def annotate(pil_image, results, labels):
    """Draw boxes: lime for recognised students of this class, coral for everyone else."""
    img = pil_image.convert("RGB")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default(size=max(14, img.width // 55))
    except TypeError:
        font = ImageFont.load_default()
    for r in results:
        l, t, rr, b = r["box"]
        label = labels.get(r["student_id"])
        color = (200, 242, 92) if label else (251, 113, 133)
        draw.rectangle((l, t, rr, b), outline=color, width=max(3, img.width // 300))
        text = label or "Unknown"
        tb = draw.textbbox((l, t), text, font=font)
        th = tb[3] - tb[1]
        draw.rectangle((l, t - th - 10, l + (tb[2] - tb[0]) + 10, t), fill=color)
        draw.text((l + 5, t - th - 6), text, fill=(21, 19, 31), font=font)
    return img
