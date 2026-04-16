"""
Generate synthetic daily sales for 10 stores and 20 products.
Uses `db.merge()` to avoid duplicate key errors.
"""
import random
from datetime import datetime, timedelta
from app.core.database import SessionLocal
from app.core.models import Store, Product, Inventory, DailySale
from app.utils.ghana_helpers import get_region_from_city

# ---------- Data Definitions (same as before) ----------
STORES = [
    {"name": "Melcom - Accra Central", "location": "Accra Central", "city": "Accra"},
    {"name": "Shoprite - Kumasi", "location": "Kumasi City Mall", "city": "Kumasi"},
    {"name": "MaxMart - Tema", "location": "Tema Community 1", "city": "Tema"},
    {"name": "Palace Shopping Mall - Takoradi", "location": "Takoradi", "city": "Takoradi"},
    {"name": "Game City Mall - Accra", "location": "Airport City", "city": "Accra"},
    {"name": "Kumasi City Mall - Kumasi", "location": "Ahodwo", "city": "Kumasi"},
    {"name": "Tamale Shopping Centre", "location": "Central Tamale", "city": "Tamale"},
    {"name": "Cape Coast Metro", "location": "Pedu", "city": "Cape Coast"},
    {"name": "Spintex Supermarket", "location": "Spintex Road", "city": "Accra"},
    {"name": "Madina Market Hub", "location": "Madina", "city": "Accra"}
]

PRODUCTS = [
    {"sku": "RICE-5KG", "name": "Rice 5kg (Mama Gold)", "category": "groceries", "unit_price": 85.00, "lead_time": 5, "holding_cost": 0.12, "order_cost": 45.0},
    {"sku": "OIL-1L", "name": "Frytol Cooking Oil 1L", "category": "groceries", "unit_price": 28.50, "lead_time": 4, "holding_cost": 0.10, "order_cost": 40.0},
    {"sku": "SOAP-KEY", "name": "Key Soap 3-in-1", "category": "hygiene", "unit_price": 12.00, "lead_time": 3, "holding_cost": 0.15, "order_cost": 30.0},
    {"sku": "SUGAR-2KG", "name": "Sugar 2kg (Golden Spoon)", "category": "groceries", "unit_price": 22.00, "lead_time": 5, "holding_cost": 0.12, "order_cost": 40.0},
    {"sku": "COKE-50CL", "name": "Coca-Cola 50cl (crate)", "category": "beverages", "unit_price": 60.00, "lead_time": 6, "holding_cost": 0.20, "order_cost": 50.0},
    {"sku": "INDOMIE", "name": "Indomie Noodles (carton)", "category": "groceries", "unit_price": 75.00, "lead_time": 4, "holding_cost": 0.10, "order_cost": 35.0},
    {"sku": "MILO-400G", "name": "Milo 400g", "category": "beverages", "unit_price": 32.00, "lead_time": 5, "holding_cost": 0.12, "order_cost": 40.0},
    {"sku": "PEPSODENT", "name": "Toothpaste (Pepsodent)", "category": "hygiene", "unit_price": 15.00, "lead_time": 3, "holding_cost": 0.15, "order_cost": 30.0},
    {"sku": "DETTOL-500ML", "name": "Dettol Antiseptic 500ml", "category": "hygiene", "unit_price": 45.00, "lead_time": 4, "holding_cost": 0.12, "order_cost": 35.0},
    {"sku": "PAMPERS-M", "name": "Pampers Diapers (medium pack)", "category": "baby", "unit_price": 65.00, "lead_time": 7, "holding_cost": 0.15, "order_cost": 50.0},
    {"sku": "OMEPRAZOLE", "name": "Omeprazole 20mg (box)", "category": "pharmacy", "unit_price": 25.00, "lead_time": 5, "holding_cost": 0.10, "order_cost": 30.0},
    {"sku": "PARACETAMOL", "name": "Paracetamol 500mg (strip)", "category": "pharmacy", "unit_price": 8.00, "lead_time": 4, "holding_cost": 0.10, "order_cost": 25.0},
    {"sku": "CHARGER-USB", "name": "Mobile Phone Charger", "category": "electronics", "unit_price": 45.00, "lead_time": 10, "holding_cost": 0.15, "order_cost": 60.0},
    {"sku": "LED-12W", "name": "LED Bulb 12W", "category": "electronics", "unit_price": 18.00, "lead_time": 8, "holding_cost": 0.12, "order_cost": 45.0},
    {"sku": "TOMATO-PASTE", "name": "Tomato Paste (Gino) 70g", "category": "groceries", "unit_price": 5.50, "lead_time": 3, "holding_cost": 0.20, "order_cost": 30.0},
    {"sku": "BREAD-LOAF", "name": "Bread (sliced loaf)", "category": "bakery", "unit_price": 12.00, "lead_time": 1, "holding_cost": 0.30, "order_cost": 20.0},
    {"sku": "EGGS-30", "name": "Eggs (30 pcs)", "category": "dairy", "unit_price": 28.00, "lead_time": 2, "holding_cost": 0.25, "order_cost": 25.0},
    {"sku": "CHICKEN-FROZEN", "name": "Chicken (frozen) kg", "category": "meat", "unit_price": 42.00, "lead_time": 3, "holding_cost": 0.18, "order_cost": 35.0},
    {"sku": "BEANS-HONEY", "name": "Beans (honey) 1kg", "category": "groceries", "unit_price": 18.00, "lead_time": 4, "holding_cost": 0.10, "order_cost": 30.0},
    {"sku": "MAIZE-LOCAL", "name": "Maize (local) 1kg", "category": "grains", "unit_price": 10.00, "lead_time": 3, "holding_cost": 0.10, "order_cost": 25.0}
]

def seasonal_factor(date):
    day_of_year = date.timetuple().tm_yday
    if 349 <= day_of_year <= 365 or day_of_year <= 5:
        return 2.2
    if 80 <= day_of_year <= 100:
        return 0.65
    if 60 <= day_of_year <= 66:
        return 1.35
    if 325 <= day_of_year <= 335:
        return 1.8
    return 1.0

def weekly_factor(date):
    return 1.4 if date.weekday() >= 5 else 1.0

def generate_sales(store_id, product_id, start_date, days=730):
    store_base = {1:1.5,2:1.2,3:1.0,4:0.9,5:1.6,6:1.1,7:0.7,8:0.8,9:1.3,10:1.4}
    base_mult = store_base.get(store_id, 1.0)
    product_base_defaults = [120,80,200,90,150,250,60,100,40,70,30,80,15,25,180,300,120,50,90,110]
    base_demand = product_base_defaults[product_id-1] * base_mult
    sales = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        season = seasonal_factor(date)
        week = weekly_factor(date)
        noise = random.uniform(0.75, 1.25)
        if random.random() < 0.03:
            qty = 0
        else:
            qty = int(base_demand * season * week * noise)
        sales.append((date, max(0, qty)))
    return sales

def main():
    db = SessionLocal()
    
    # Insert stores (merge avoids duplicates)
    for s in STORES:
        store = db.query(Store).filter_by(name=s["name"]).first()
        if not store:
            store = Store(name=s["name"], location=s["location"], city=s["city"], region=get_region_from_city(s["city"]))
            db.add(store)
    db.commit()
    
    # Insert products
    for p in PRODUCTS:
        prod = db.query(Product).filter_by(sku=p["sku"]).first()
        if not prod:
            prod = Product(
                sku=p["sku"], name=p["name"], category=p["category"],
                unit_price=p["unit_price"], lead_time_days=p["lead_time"],
                holding_cost_pct=p["holding_cost"], order_cost=p["order_cost"]
            )
            db.add(prod)
    db.commit()
    
    # Get all stores and products
    stores = db.query(Store).all()
    products = db.query(Product).all()
    start_date = datetime.now() - timedelta(days=730)
    
    # Generate daily sales only if not already present
    for store in stores:
        for product in products:
            print(f"Processing {store.name} - {product.name}")
            sales_list = generate_sales(store.id, product.id, start_date, 730)
            for sale_date, qty in sales_list:
                # Check if this exact row exists
                exists = db.query(DailySale).filter_by(
                    store_id=store.id, product_id=product.id, sale_date=sale_date
                ).first()
                if not exists:
                    db.add(DailySale(store_id=store.id, product_id=product.id, sale_date=sale_date, quantity_sold=qty))
            # Inventory: create if missing
            inv = db.query(Inventory).filter_by(store_id=store.id, product_id=product.id).first()
            if not inv:
                db.add(Inventory(store_id=store.id, product_id=product.id, current_stock=random.randint(200, 2000)))
    db.commit()
    db.close()
    print("✅ Synthetic data generated (no duplicates).")

if __name__ == "__main__":
    main()