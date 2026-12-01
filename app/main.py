"""Authenticated application tracker with persistence and health endpoints."""

import logging
import os
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Response
from fastapi.responses import FileResponse
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import DateTime, String, create_engine, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

logger = logging.getLogger("launchops")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./launchops.db")
API_KEY = os.getenv("API_KEY", "")
VERSION = os.getenv("APP_VERSION", "local")
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)


class Base(DeclarativeBase):
    pass


class Application(Base):
    __tablename__ = "applications"
    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(160))
    status: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class ApplicationInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    company: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=160)
    status: Literal["Applied", "Interview", "Offer", "Rejected"] = "Applied"


class ApplicationOutput(ApplicationInput):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


def session():
    with Session(engine) as database:
        yield database


def authorize(key: str = Depends(APIKeyHeader(name="X-API-Key", auto_error=False))):
    if not key or not secrets.compare_digest(key, API_KEY):
        raise HTTPException(status_code=401, detail="A valid X-API-Key is required")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if len(API_KEY) < 24:
        raise RuntimeError("Set API_KEY to a random value of at least 24 characters")
    Base.metadata.create_all(engine)
    yield
    engine.dispose()


app = FastAPI(title="LaunchOps", version="1.0.0", lifespan=lifespan)
protected = [Depends(authorize)]


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/health/live")
def live():
    return {"status": "alive", "version": VERSION}


@app.get("/health/ready")
def ready(database: Session = Depends(session)):
    try:
        database.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Database readiness failed")
        raise HTTPException(status_code=503, detail="Database unavailable") from None
    return {"status": "ready", "version": VERSION}


@app.get("/api/applications", response_model=list[ApplicationOutput], dependencies=protected)
def listing(
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    database: Session = Depends(session),
):
    return database.scalars(
        select(Application).order_by(Application.id.desc()).offset(offset).limit(limit)
    ).all()


@app.post("/api/applications", response_model=ApplicationOutput, status_code=201,
          dependencies=protected)
def create(payload: ApplicationInput, database: Session = Depends(session)):
    item = Application(**payload.model_dump())
    database.add(item)
    database.commit()
    database.refresh(item)
    return item


@app.put("/api/applications/{item_id}", response_model=ApplicationOutput, dependencies=protected)
def update(item_id: int, payload: ApplicationInput, database: Session = Depends(session)):
    item = database.get(Application, item_id)
    if item is None:
        raise HTTPException(404, "Application not found")
    for field, value in payload.model_dump().items():
        setattr(item, field, value)
    database.commit()
    database.refresh(item)
    return item


@app.delete("/api/applications/{item_id}", status_code=204, dependencies=protected)
def delete(item_id: int, database: Session = Depends(session)):
    item = database.get(Application, item_id)
    if item is None:
        raise HTTPException(404, "Application not found")
    database.delete(item)
    database.commit()
    return Response(status_code=204)
