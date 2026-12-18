"""FastAPI application: /health, /ready and /predict."""
from fastapi import FastAPI, HTTPException, Request
from contextlib import asynccontextmanager
import uuid
from .schemas import PredictionResponse, PredictionRequest
from .model_loader import load_model
from .config import get_settings
from .inference import predict_records

MODEL_PATH, API_KEYS, LOG_LEVEL=get_settings()

@asynccontextmanager
async def lifespan(app:FastAPI):
    pipeline, metadata=load_model(MODEL_PATH)
    app.state.metadata = metadata
    app.state.pipeline = pipeline
    yield

app=FastAPI(title='Diamond Price API', lifespan=lifespan)

@app.get("/ready")
async def ready(request:Request):
    metadata = request.app.state.metadata
    pipeline = request.app.state.pipeline

    if pipeline is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {"status": "ready", "model_version":metadata["model_version"]}


@app.get('/')
async def root():
    return {'message':'Welcome to Diamond pirce API'}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/predict", response_model=PredictionResponse)
async def predict(req:PredictionRequest, request:Request):
    metadata = request.app.state.metadata
    pipeline = request.app.state.pipeline

    request_id = str(uuid.uuid4())
    return PredictionResponse(
        predictions= predict_records(pipeline, req.records),
        model_version= metadata["model_version"],
        request_id= request_id
    )