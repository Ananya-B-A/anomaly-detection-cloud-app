import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
from pathlib import Path
from .config import settings
import logging
import smtplib
from email.message import EmailMessage

Path("models").mkdir(exist_ok=True)

logger = logging.getLogger("anomaly")
logger.setLevel(logging.INFO)
fh = logging.FileHandler(settings.LOG_PATH)
fh.setLevel(logging.INFO)
logger.addHandler(fh)

def train_from_dataframe(df: pd.DataFrame, n_estimators=100, contamination=0.01):
    # simple preprocessing: drop NaNs and use numeric columns
    df = df.select_dtypes(include=[np.number]).dropna()
    if df.shape[0] < 5:
        raise ValueError("Not enough data to train. Provide at least 5 numeric rows.")
    model = IsolationForest(n_estimators=n_estimators, contamination=contamination, random_state=42)
    model.fit(df.values)
    joblib.dump({"model": model, "columns": list(df.columns)}, settings.MODEL_PATH)
    return {"trained_rows": df.shape[0], "features": list(df.columns)}

def load_model():
    if Path(settings.MODEL_PATH).exists():
        data = joblib.load(settings.MODEL_PATH)
        return data["model"], data["columns"]
    return None, None

def predict_instance(instance: list):
    model, cols = load_model()
    if model is None:
        raise RuntimeError("Model not trained. Call /train first.")
    # convert to 2D array
    arr = np.array(instance).reshape(1, -1)
    if arr.shape[1] != len(cols):
        raise ValueError(f"Model expects {len(cols)} features: {cols}. Got {arr.shape[1]}.")
    score = model.decision_function(arr)[0]  # higher == more normal
    pred = model.predict(arr)[0]  # -1 anomaly, 1 normal
    is_anomaly = (pred == -1)
    # log
    logger.info(f"instance={instance} score={score:.4f} anomaly={is_anomaly}")
    return {"is_anomaly": bool(is_anomaly), "score": float(score)}

def send_email_alert(subject: str, body: str):
    # only if SMTP configured
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD or not settings.ALERT_RECIPIENT:
        logger.info("SMTP not configured; skipping email alert.")
        return False
    try:
        msg = EmailMessage()
        msg["From"] = settings.SMTP_USER
        msg["To"] = settings.ALERT_RECIPIENT
        msg["Subject"] = subject
        msg.set_content(body)
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            smtp.send_message(msg)
        logger.info("Email alert sent.")
        return True
    except Exception as e:
        logger.exception("Failed to send alert email.")
        return False
