import os
from contextlib import asynccontextmanager
from datetime import date, datetime

import dlt
import requests as http_requests
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from db import get_db, init_db
from models import Customer
from dotenv import load_dotenv

load_dotenv()

FLASK_BASE_URL = os.getenv("FLASK_BASE_URL", "http://mock-server:5000")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Customer Pipeline Service", lifespan=lifespan)


@dlt.resource(name="customers", primary_key="customer_id", write_disposition="merge")
def customers_resource():
    """Fetches all customers from the Flask mock API with automatic pagination."""
    page = 1
    limit = 100
    while True:
        response = http_requests.get(
            f"{FLASK_BASE_URL}/api/customers",
            params={"page": page, "limit": limit},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        batch = data.get("data", [])
        if not batch:
            break
        for item in batch:
            yield item
        if len(batch) < limit:
            break
        page += 1


def _parse_dates(record: dict) -> dict:
    dob = record.get("date_of_birth")
    if dob and isinstance(dob, str):
        record["date_of_birth"] = date.fromisoformat(dob)
    created = record.get("created_at")
    if created and isinstance(created, str):
        record["created_at"] = datetime.fromisoformat(created)
    return record


def _serialize(c: Customer) -> dict:
    return {
        "customer_id": c.customer_id,
        "first_name": c.first_name,
        "last_name": c.last_name,
        "email": c.email,
        "phone": c.phone,
        "address": c.address,
        "date_of_birth": c.date_of_birth.isoformat() if c.date_of_birth else None,
        "account_balance": float(c.account_balance) if c.account_balance is not None else None,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    try:
        records = [_parse_dates(item) for item in customers_resource()]
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch from mock server: {e}")

    if not records:
        return {"status": "success", "records_processed": 0}

    stmt = pg_insert(Customer).values(records)
    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_={
            "first_name": stmt.excluded.first_name,
            "last_name": stmt.excluded.last_name,
            "email": stmt.excluded.email,
            "phone": stmt.excluded.phone,
            "address": stmt.excluded.address,
            "date_of_birth": stmt.excluded.date_of_birth,
            "account_balance": stmt.excluded.account_balance,
            "created_at": stmt.excluded.created_at,
        },
    )
    db.execute(stmt)
    db.commit()

    return {"status": "success", "records_processed": len(records)}


@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    offset = (page - 1) * limit
    total = db.query(Customer).count()
    customers = db.query(Customer).offset(offset).limit(limit).all()
    return {
        "data": [_serialize(c) for c in customers],
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return _serialize(customer)
