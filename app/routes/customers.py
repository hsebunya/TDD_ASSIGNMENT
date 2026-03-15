"""app/routes/customers.py"""
import logging
from fastapi import APIRouter, HTTPException
from app.services.payment_service import PaymentService
from app.repos.fake_payment_repo import FakePaymentRepo

logger = logging.getLogger(__name__)
router = APIRouter()
service = PaymentService(FakePaymentRepo())

@router.post("/customers", status_code=201)
def create_customer(body: dict):
    name = body.get("name")
    email = body.get("email")

    if not name or not email:
        raise HTTPException(status_code=400, detail="name and email are required")
    if len(name) > 100:
        raise HTTPException(status_code=400, detail="Name too long")

    try:
        return service.create_customer(name, email)
    except ValueError as e:
        msg = str(e)
        if "already exists" in msg.lower():
            raise HTTPException(status_code=409, detail=msg)
        raise HTTPException(status_code=400, detail=msg)
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")

@router.get("/customers/{customer_id}")
def get_customer(customer_id: str):
    try:
        customer = service.get_customer(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer
    except HTTPException:
        raise
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")

@router.get("/customers/{customer_id}/payments")
def get_customer_payments(customer_id: str):
    try:
        customer = service.get_customer(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return service.get_payments_for_customer(customer_id)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")
