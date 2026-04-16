from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.inventory_service import InventoryService

router = APIRouter()

@router.get("/{store_id}/{product_id}")
def get_inventory_status(store_id: int, product_id: int, db: Session = Depends(get_db)):
    service = InventoryService(db)
    return service.get_status(store_id, product_id)

@router.post("/{store_id}/{product_id}/update")
def update_stock(store_id: int, product_id: int, new_stock: int, db: Session = Depends(get_db)):
    service = InventoryService(db)
    return service.update_stock(store_id, product_id, new_stock)