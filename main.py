import os
import datetime
from fastapi import FastAPI
from pydantic import BaseModel
from contextlib import asynccontextmanager

# SQLAlchemy async tools
from sqlalchemy import Column, Integer, Float
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker

# ==========================================
# 1. INFRASTRUCTURE & DATABASE CONFIG
# ==========================================
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql+asyncpg://fake_user:fake_password@db-server:5432/fake_db"
)
# Database engine and session factory
engine = create_async_engine(DATABASE_URL, echo=True)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# ==========================================
# 2. DATA MODELS & SCHEMAS
# ==========================================
# Database Table Schema (SQLAlchemy)
Base = declarative_base()

class TelemetryModel(Base):
    __tablename__ = "transformer_telemetry"
    
    id = Column(Integer, primary_key=True)
    current = Column(Float)
    voltage = Column(Float)
    temperature = Column(Float)

# API Request Validation Schema (Pydantic)
class TelemetryScheme(BaseModel):
    current: float
    voltage: float
    temperature: float

# ==========================================
# 3. LIFECYCLE & APPLICATION SETUP
# ==========================================
# App startup and shutdown protocols
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Clean up database connections on shutdown
    await engine.dispose()

# Initialize FastAPI with lifecycle manager
app = FastAPI(lifespan=lifespan)

# ==========================================
# 4. API ENDPOINTS (ROUTES)
# ==========================================
@app.post("/telemetry")
async def receive(data: TelemetryScheme):
    # Open async session, save data, and commit to PostgreSQL
    async with async_session() as session:
        new_data = TelemetryModel(
            current=data.current,
            voltage=data.voltage,
            temperature=data.temperature
        )
        session.add(new_data)
        await session.commit()
        
    return {"message": "Data received and saved to PostgreSQL successfully"}
