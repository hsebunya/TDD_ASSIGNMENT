"""app/routes/payments.py"""
import logging
from fastapi import APIRouter, HTTPException
from app.services.payment_service import PaymentService
from app.repos.fake_payment_repo import FakePaymentRepo

logger = logging.getLogger(__name__)
router = APIRouter()
service = PaymentService(FakePaymentRepo())

@router.post("/payments", status_code=201)
def create_payment(body: dict | None = None):
    if not body:
        raise HTTPException(status_code=400, detail="Request body required")

    customer_id = body.get("customerId")
    amount = body.get("amount")
    currency = body.get("currency")

    if customer_id is None or amount is None or currency is None:
        raise HTTPException(status_code=400, detail="customerId, amount and currency are required")
    if not currency:
        raise HTTPException(status_code=400, detail="Invalid currency")

    try:
        return service.create_payment(customer_id, amount, currency)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")

@router.get("/payments")
def get_payments():
    try:
        return service.get_all_payments()
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")

@router.get("/payments/{payment_id}")
def get_payment(payment_id: str):
    try:
        payment = service.get_payment(payment_id)
        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found")
        return payment
    except HTTPException:
        raise
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")

@router.post("/payments/{payment_id}/capture")
def capture_payment(payment_id: str):
    try:
        return service.capture(payment_id)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower():
            raise HTTPException(status_code=404, detail=msg)
        raise HTTPException(status_code=409, detail=msg)
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")

@router.post("/payments/{payment_id}/fail")
def fail_payment(payment_id: str):
    try:
        return service.fail(payment_id)
    except ValueError as e:
        msg = str(e)
        if "not found" in msg.lower():
            raise HTTPException(status_code=404, detail=msg)
        raise HTTPException(status_code=409, detail=msg)
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")
