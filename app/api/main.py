from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import forecast, inventory, procurement, contracts
from app.core.database import engine, Base
from app.core.logging_config import setup_logging

# Setup logging
setup_logging()

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI instance
app = FastAPI(
    title="RetailPredict GH API",
    description="Demand forecasting and procurement intelligence for Ghanaian retail",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS – allow any origin for demo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(forecast.router, prefix="/api/v1/forecast", tags=["Forecast"])
app.include_router(inventory.router, prefix="/api/v1/inventory", tags=["Inventory"])
app.include_router(procurement.router, prefix="/api/v1/procurement", tags=["Procurement"])
app.include_router(contracts.router, prefix="/api/v1/contracts", tags=["Contracts"])

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "RetailPredict GH"}

# This is the variable that uvicorn expects: "app"