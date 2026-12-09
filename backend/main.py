from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
from pathlib import Path

app = FastAPI(
    title="JewelMind AI API",
    description="Backend service for JewelMind AI Data Pipeline and Forecasting.",
    version="1.0.0"
)

# Allow the frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OUT_DIR = Path("outputs")

@app.get("/api/summary")
def get_summary():
    """Returns the clean data summary and coverage statistics."""
    with open(OUT_DIR / "summary.json", "r") as f:
        return json.load(f)

@app.get("/api/forecast")
def get_forecast():
    """Returns the preliminary Random Forest and Baseline forecasts."""
    with open(OUT_DIR / "forecast.json", "r") as f:
        return json.load(f)