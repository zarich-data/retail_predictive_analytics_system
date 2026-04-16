from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.core.database import get_db
from app.services.forecast_service import ForecastService

router = APIRouter()

@router.get("/{store_id}/{product_id}")
def get_forecast(
    store_id: int,
    product_id: int,
    days: int = Query(30, ge=1, le=90),
    db: Session = Depends(get_db)
):
    """Generate 30‑day demand forecast with 80% prediction intervals."""
    service = ForecastService(db)
    result = service.get_forecast(store_id, product_id, days)
    if result is None:
        raise HTTPException(status_code=404, detail="Not enough data or forecast failed")
    return result

@router.get("/stores/{store_id}/alerts")
def get_stockout_alerts(
    store_id: int,
    threshold: float = Query(0.3, ge=0, le=1),
    db: Session = Depends(get_db)
):
    """Return products with stockout probability > threshold."""
    service = ForecastService(db)
    return service.get_stockout_alerts(store_id, threshold)