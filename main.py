import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.predictor import predict_stock
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Fingrow Pro V2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictRequest(BaseModel):
    ticker: str
    fmp_api_key: Optional[str] = None
    horizon: str

@app.post('/predict')
async def predict(req: PredictRequest):
    try:
        key = req.fmp_api_key or os.environ.get('FMP_API_KEY')
        result = predict_stock(req.ticker.upper(), req.horizon, key)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get('/health')
async def health():
    return {"status": "ok"}
