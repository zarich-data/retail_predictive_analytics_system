import pandas as pd
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.ml.forecast_engine import ForecastEngine
from app.core.models import DailySale, Product, Store, Forecast as ForecastModel

class ForecastService:
    def __init__(self, db: Session):
        self.db = db

    def get_forecast(self, store_id: int, product_id: int, days: int = 30):
        # Fetch last 180 days of sales
        cutoff = datetime.now() - timedelta(days=180)
        sales = self.db.query(DailySale).filter(
            DailySale.store_id == store_id,
            DailySale.product_id == product_id,
            DailySale.sale_date >= cutoff
        ).order_by(DailySale.sale_date).all()
        
        if len(sales) < 14:
            return None
        
        df = pd.DataFrame([(s.sale_date, s.quantity_sold) for s in sales], columns=["ds", "y"])
        engine = ForecastEngine()
        engine.train(df)
        forecast_df = engine.forecast(df, periods=days)
        
        # Store in DB
        for _, row in forecast_df.iterrows():
            existing = self.db.query(ForecastModel).filter(
                ForecastModel.store_id == store_id,
                ForecastModel.product_id == product_id,
                ForecastModel.forecast_date == row["ds"].date()
            ).first()
            if not existing:
                f = ForecastModel(
                    store_id=store_id,
                    product_id=product_id,
                    forecast_date=row["ds"].date(),
                    predicted_quantity=row["yhat"],
                    lower_bound_80=row["yhat_lower"],
                    upper_bound_80=row["yhat_upper"]
                )
                self.db.add(f)
        self.db.commit()
        
        product = self.db.query(Product).get(product_id)
        store = self.db.query(Store).get(store_id)
        return {
            "product_id": product_id,
            "product_name": product.name,
            "store_name": store.name,
            "forecast": [
                {"date": row["ds"].date().isoformat(),
                 "predicted": round(row["yhat"], 1),
                 "lower": round(row["yhat_lower"], 1),
                 "upper": round(row["yhat_upper"], 1)}
                for _, row in forecast_df.iterrows()
            ]
        }

    def get_stockout_alerts(self, store_id: int, threshold: float):
        # Simplified: get latest forecast for each product and compute probability from upper/lower
        # For production, you would use a more robust method.
        from app.core.models import Product, Forecast
        products = self.db.query(Product).all()
        alerts = []
        for prod in products:
            latest_forecast = self.db.query(Forecast).filter(
                Forecast.store_id == store_id,
                Forecast.product_id == prod.id
            ).order_by(Forecast.forecast_date.desc()).first()
            if latest_forecast and latest_forecast.upper_bound_80:
                # Mock probability: if upper bound is close to current stock? 
                # We'll compute properly in procurement service.
                pass
        return alerts