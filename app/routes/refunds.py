"""app/routes/refunds.py"""
import logging
from fastapi import APIRouter, HTTPException
from app.services.payment_service import PaymentService
from app.repos.fake_payment_repo import FakePaymentRepo

logger = logging.getLogger(__name__)
router = APIRouter()
service = PaymentService(FakePaymentRepo())

@router.post("/refunds", status_code=201)
def create_refund(body: dict):
    payment_id = body.get("paymentId")
    amount = body.get("amount")

    if not payment_id or amount is None:
        raise HTTPException(status_code=400, detail="paymentId and amount are required")

    try:
        return service.refund(payment_id, amount)
    except ValueError as e:
        msg = str(e)
        if "exceeds" in msg.lower():
            raise HTTPException(status_code=422, detail=msg)
        if "not found" in msg.lower():
            raise HTTPException(status_code=404, detail=msg)
        raise HTTPException(status_code=400, detail=msg)
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")

@router.get("/refunds/{refund_id}")
def get_refund(refund_id: str):
    try:
        refund = service.get_refund(refund_id)
        if not refund:
            raise HTTPException(status_code=404, detail="Refund not found")
        return refund
    except HTTPException:
        raise
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail="Something went wrong")
