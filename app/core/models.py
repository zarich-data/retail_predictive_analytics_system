"""
Database models for RetailPredict GH.
Includes 10+ stores and 20+ products (Ghanaian retail).
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Date, Boolean, ForeignKey, Numeric, Text, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class Store(Base):
    __tablename__ = "stores"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    location = Column(String, nullable=False)   # e.g., "Accra Mall"
    city = Column(String, nullable=False)       # Accra, Kumasi, Tamale, Takoradi, Cape Coast
    region = Column(String)                     # Greater Accra, Ashanti, etc.
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    
    inventories = relationship("Inventory", back_populates="store", cascade="all, delete-orphan")
    daily_sales = relationship("DailySale", back_populates="store", cascade="all, delete-orphan")
    forecasts = relationship("Forecast", back_populates="store")
    recommendations = relationship("ProcurementRecommendation", back_populates="store")
    contracts = relationship("SubscriptionContract", back_populates="store")

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    category = Column(String, index=True)   # groceries, beverages, hygiene, electronics, pharmacy
    subcategory = Column(String)
    unit_price = Column(Numeric(10,2), nullable=False)   # in GHS
    lead_time_days = Column(Integer, default=5)
    holding_cost_pct = Column(Float, default=0.15)  # 15% per year
    order_cost = Column(Numeric(10,2), default=50.0)  # fixed cost per order
    created_at = Column(DateTime, server_default=func.now())
    
    inventories = relationship("Inventory", back_populates="product")
    daily_sales = relationship("DailySale", back_populates="product")
    forecasts = relationship("Forecast", back_populates="product")
    recommendations = relationship("ProcurementRecommendation", back_populates="product")
    contracts = relationship("SubscriptionContract", back_populates="product")

class Inventory(Base):
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    current_stock = Column(Integer, default=0)
    reorder_point = Column(Float, default=0.0)
    safety_stock = Column(Float, default=0.0)
    last_updated = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    store = relationship("Store", back_populates="inventories")
    product = relationship("Product", back_populates="inventories")

class DailySale(Base):
    __tablename__ = "daily_sales"
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    sale_date = Column(Date, nullable=False)
    quantity_sold = Column(Integer, nullable=False)
    revenue = Column(Numeric(10,2), nullable=True)
    
    store = relationship("Store", back_populates="daily_sales")
    product = relationship("Product", back_populates="daily_sales")
    
    __table_args__ = (UniqueConstraint('store_id', 'product_id', 'sale_date', name='unique_sale_per_day'),)

class Forecast(Base):
    __tablename__ = "forecasts"
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    forecast_date = Column(Date, nullable=False)
    predicted_quantity = Column(Float)
    lower_bound_80 = Column(Float)
    upper_bound_80 = Column(Float)
    created_at = Column(DateTime, server_default=func.now())
    
    store = relationship("Store", back_populates="forecasts")
    product = relationship("Product", back_populates="forecasts")

class ProcurementRecommendation(Base):
    __tablename__ = "procurement_recommendations"
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    recommended_order_qty = Column(Integer)
    days_until_stockout = Column(Integer)
    stockout_probability = Column(Float)
    created_at = Column(DateTime, server_default=func.now())
    
    store = relationship("Store", back_populates="recommendations")
    product = relationship("Product", back_populates="recommendations")

class SubscriptionContract(Base):
    __tablename__ = "subscription_contracts"
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    guaranteed_monthly_qty = Column(Integer)
    fixed_monthly_price_ghs = Column(Numeric(10,2))
    overage_unit_price_ghs = Column(Numeric(10,2))
    contract_start = Column(Date)
    contract_end = Column(Date)
    is_active = Column(Boolean, default=True)
    
    store = relationship("Store", back_populates="contracts")
    product = relationship("Product", back_populates="contracts")