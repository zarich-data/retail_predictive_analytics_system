from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.procurement_service import ProcurementService

router = APIRouter()

@router.get("/suggest/{store_id}/{product_id}")
def suggest_contract(store_id: int, product_id: int, db: Session = Depends(get_db)):
    service = ProcurementService(db)
    return service.suggest_subscription_contract(store_id, product_id)