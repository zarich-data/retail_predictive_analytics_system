from prefect import flow, task
from app.services.forecast_service import ForecastService
from app.services.procurement_service import ProcurementService
from app.core.database import SessionLocal
from app.core.models import Store, Product

@task
def refresh_all_forecasts():
    db = SessionLocal()
    stores = db.query(Store).all()
    products = db.query(Product).all()
    for s in stores:
        for p in products:
            ForecastService(db).get_forecast(s.id, p.id, days=30)
    db.close()

@task
def auto_reorder():
    db = SessionLocal()
    ProcurementService(db).auto_reorder_all()
    db.close()

@flow(name="Daily Retail Intelligence Flow")
def daily_flow():
    refresh_all_forecasts()
    auto_reorder()

if __name__ == "__main__":
    daily_flow()