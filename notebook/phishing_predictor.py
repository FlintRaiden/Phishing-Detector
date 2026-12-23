"""Prediksi phishing dari 30 fitur website/URL (bukan dari teks postingan)."""
from pathlib import Path

import joblib
import pandas as pd

DEFAULT_DIR = Path(__file__).resolve().parent / "saved_model"


def load_artifacts(model_dir=DEFAULT_DIR):
    """Muat model. Hanya muat file .pkl buatan sendiri (pickle bisa menjalankan kode)."""
    model_dir = Path(model_dir)
    names = ("naive_bayes_model.pkl", "feature_columns.pkl", "model_metadata.pkl")
    missing = [n for n in names if not (model_dir / n).is_file()]
    if missing:
        raise FileNotFoundError(f"File model tidak ada di {model_dir}: {missing}. Jalankan notebook dahulu.")
    return tuple(joblib.load(model_dir / n) for n in names)


def predict_phishing(input_data, artifacts=None):
    """input_data: dict (1 data) -> dict; list of dict / DataFrame -> list."""
    model, features, meta = artifacts or load_artifacts()
    single = isinstance(input_data, dict)
    frame = pd.DataFrame([input_data] if single else input_data)
    frame.columns = [str(c).strip() for c in frame.columns]

    missing = [f for f in features if f not in frame.columns]
    extra = [c for c in frame.columns if c not in features]
    if frame.empty or missing or extra:
        raise ValueError(f"Fitur tidak sesuai. Kurang: {missing}. Berlebih: {extra}.")
    frame = frame[features]
    for f in features:
        if not frame[f].isin(meta["allowed_values"][f]).all():
            raise ValueError(f"Nilai '{f}' harus salah satu dari {meta['allowed_values'][f]}.")
    frame = frame.astype(int)

    classes = list(model.classes_)
    proba = model.predict_proba(frame)
    results = []
    for row in proba:
        p = float(row[classes.index(-1)])
        label = -1 if p >= meta["threshold"] else 1
        results.append({
            "label": meta["labels"][label],
            "class": label,
            "probability_phishing": p,
            "probability_legitimate": 1.0 - p,
        })
    return results[0] if single else results
