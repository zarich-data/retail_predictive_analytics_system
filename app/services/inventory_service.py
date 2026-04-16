from sqlalchemy.orm import Session
from app.core.models import Inventory, Product, Store

class InventoryService:
    def __init__(self, db: Session):
        self.db = db

    def get_status(self, store_id: int, product_id: int):
        inv = self.db.query(Inventory).filter(
            Inventory.store_id == store_id,
            Inventory.product_id == product_id
        ).first()
        if not inv:
            return {"error": "No inventory record"}
        product = self.db.query(Product).get(product_id)
        return {
            "product": product.name,
            "current_stock": inv.current_stock,
            "reorder_point": inv.reorder_point,
            "safety_stock": inv.safety_stock
        }

    def update_stock(self, store_id: int, product_id: int, new_stock: int):
        inv = self.db.query(Inventory).filter(
            Inventory.store_id == store_id,
            Inventory.product_id == product_id
        ).first()
        if not inv:
            inv = Inventory(store_id=store_id, product_id=product_id, current_stock=new_stock)
            self.db.add(inv)
        else:
            inv.current_stock = new_stock
        self.db.commit()
        return {"message": "Stock updated", "new_stock": new_stock}