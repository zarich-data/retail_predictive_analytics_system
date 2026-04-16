from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.procurement_service import ProcurementService

router = APIRouter()

@router.get("/recommend/{store_id}/{product_id}")
def get_recommendation(store_id: int, product_id: int, db: Session = Depends(get_db)):
    service = ProcurementService(db)
    return service.generate_recommendation(store_id, product_id)

@router.post("/auto-order")
def trigger_auto_orders(db: Session = Depends(get_db)):
    """Endpoint for daily cron job to auto‑reorder."""
    service = ProcurementService(db)
    return service.auto_reorder_all()