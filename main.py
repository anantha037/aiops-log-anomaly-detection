from contextlib import asynccontextmanager
import re
import joblib
from fastapi import FastAPI
from pydantic import BaseModel

# In-memory storage for loaded ML models
ml_models = {}

def clean_message(msg: str) -> str:
    # Mask Block IDs (e.g. blk_38865049064139660 or blk_-6952295868487656571)
    msg = re.sub(r'blk_-?\d+', '<BLOCK_ID>', msg)
    # Mask IP and ports (e.g. 10.251.73.220:50010 or /10.251.42.84)
    msg = re.sub(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(:\d+)?', '<IP_PORT>', msg)
    # Mask general standalone numbers
    msg = re.sub(r'\b\d+\b', '<NUM>', msg)
    # Standardize whitespace
    msg = re.sub(r'\s+', ' ', msg).strip()
    return msg

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load model and vectorizer on startup
    print("Loading serialized Isolation Forest model and TF-IDF Vectorizer...")
    ml_models["anomaly_detector"] = joblib.load("anomaly_detector.pkl")
    ml_models["tfidf_vectorizer"] = joblib.load("tfidf_vectorizer.pkl")
    print("Models loaded successfully into memory.")
    yield
    # Clean up and release models on shutdown
    ml_models.clear()
    print("Models unloaded.")

app = FastAPI(
    title="Log Anomaly Detection Service",
    description="Real-time log scoring service using unsupervised learning (Isolation Forest).",
    version="1.0.0",
    lifespan=lifespan
)

class LogInput(BaseModel):
    message: str

@app.post("/score-log")
async def score_log(log_input: LogInput):
    # 1. Clean raw log message
    cleaned = clean_message(log_input.message)
    
    # 2. Vectorize cleaned message
    vectorizer = ml_models["tfidf_vectorizer"]
    vectorized_message = vectorizer.transform([cleaned])
    
    # 3. Predict using Isolation Forest
    clf = ml_models["anomaly_detector"]
    prediction = clf.predict(vectorized_message)[0]
    anomaly_score = clf.decision_function(vectorized_message)[0]
    
    # Map predictions: -1 -> Anomaly, 1 -> Normal
    is_anomaly = bool(prediction == -1)
    
    return {
        "is_anomaly": is_anomaly,
        "anomaly_score": float(anomaly_score),
        "cleaned_message": cleaned
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
