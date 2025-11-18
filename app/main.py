from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import pandas as pd
import io
import os

from .model_utils import train_from_dataframe, predict_instance, send_email_alert, load_model
from .config import settings

app = FastAPI(title="Anomaly Detection MVP")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mount /static → correct path
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
async def root():
    # Serve index.html from static/
    return FileResponse(os.path.join(static_dir, "index.html"))

@app.post("/train")
async def train(file: UploadFile = File(...), n_estimators: int = 100, contamination: float = 0.01):
    content = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read CSV: {e}")
    try:
        meta = train_from_dataframe(df, n_estimators=n_estimators, contamination=contamination)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return JSONResponse(content={"status": "trained", "meta": meta})

@app.post("/predict")
async def predict(payload: dict, background_tasks: BackgroundTasks):
    if "instance" not in payload:
        raise HTTPException(status_code=400, detail="payload must include 'instance'")
    instance = payload["instance"]
    res = predict_instance(instance)

    if res["is_anomaly"]:
        subject = "ANOMALY DETECTED"
        body = f"Instance={instance}, Score={res['score']:.4f}"
        background_tasks.add_task(send_email_alert, subject, body)

    return JSONResponse(content=res)
