from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import numpy as np
from app.ml.inventory_engine import InventoryEngine
from app.ml.contract_engine import ContractEngine
from app.core.models import Product, Store, Inventory, DailySale, ProcurementRecommendation
from app.services.forecast_service import ForecastService

class ProcurementService:
    def __init__(self, db: Session):
        self.db = db

    def generate_recommendation(self, store_id: int, product_id: int):
        # Get product details
        product = self.db.query(Product).get(product_id)
        if not product:
            return {"error": "Product not found"}
        
        # Get current inventory
        inventory = self.db.query(Inventory).filter(
            Inventory.store_id == store_id,
            Inventory.product_id == product_id
        ).first()
        if not inventory:
            return {"error": "No inventory record"}
        
        # Get forecasted demand for next lead time days
        forecast_service = ForecastService(self.db)
        forecast_data = forecast_service.get_forecast(store_id, product_id, days=product.lead_time_days + 7)
        if not forecast_data:
            return {"error": "Insufficient data for forecast"}
        
        # Extract forecasted quantities
        predicted_daily = [f["predicted"] for f in forecast_data["forecast"]]
        avg_daily_demand = np.mean(predicted_daily)
        std_demand = np.std(predicted_daily)
        
        # Compute reorder point and safety stock
        z = InventoryEngine.z_score_for_service_level(0.95)
        safety = InventoryEngine.safety_stock(z, std_demand, product.lead_time_days)
        rop = InventoryEngine.reorder_point(avg_daily_demand, product.lead_time_days, safety)
        
        # Update inventory record with computed values
        inventory.reorder_point = rop
        inventory.safety_stock = safety
        self.db.commit()
        
        # Days until stockout (simplified)
        current_stock = inventory.current_stock
        if avg_daily_demand > 0:
            days_until = current_stock / avg_daily_demand
        else:
            days_until = 999
        
        # Stockout probability (if days_until < lead_time)
        stockout_prob = max(0, min(1, 1 - (days_until / product.lead_time_days))) if product.lead_time_days > 0 else 0
        
        # Recommended order quantity (EOQ)
        annual_demand = avg_daily_demand * 365
        holding_cost_per_unit = float(product.unit_price) * product.holding_cost_pct
        eoq = InventoryEngine.eoq(annual_demand, float(product.order_cost), holding_cost_per_unit)
        recommended_qty = max(eoq, rop - current_stock) if current_stock < rop else 0
        
        # Save recommendation
        rec = ProcurementRecommendation(
            store_id=store_id,
            product_id=product_id,
            recommended_order_qty=int(recommended_qty),
            days_until_stockout=int(days_until),
            stockout_probability=stockout_prob
        )
        self.db.add(rec)
        self.db.commit()
        
        return {
            "product_id": product_id,
            "product_name": product.name,
            "current_stock": current_stock,
            "reorder_point": round(rop, 1),
            "safety_stock": round(safety, 1),
            "avg_daily_demand": round(avg_daily_demand, 1),
            "recommended_order_qty": int(recommended_qty),
            "days_until_stockout": int(days_until),
            "stockout_probability": round(stockout_prob, 2)
        }
    
    def auto_reorder_all(self):
        stores = self.db.query(Store).all()
        orders_placed = []
        for store in stores:
            products = self.db.query(Product).all()
            for product in products:
                rec = self.generate_recommendation(store.id, product.id)
                if rec.get("recommended_order_qty", 0) > 0:
                    orders_placed.append(rec)
        return {"auto_orders_placed": len(orders_placed), "details": orders_placed}
    
    def suggest_subscription_contract(self, store_id: int, product_id: int):
        # Get forecasted monthly demand
        forecast_service = ForecastService(self.db)
        forecast_data = forecast_service.get_forecast(store_id, product_id, days=30)
        if not forecast_data:
            return {"error": "Cannot generate contract without forecast"}
        total_monthly = sum(f["predicted"] for f in forecast_data["forecast"])
        product = self.db.query(Product).get(product_id)
        contract = ContractEngine.generate_subscription(
            product_name=product.name,
            forecasted_monthly_qty=total_monthly,
            current_unit_price=product.unit_price,
            buffer_percent=0.10,
            discount_percent=0.05,
            overage_multiplier=1.20
        )
        return contract