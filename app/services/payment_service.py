"""
app/services/payment_service.py
Business logic layer.
Simplified for readability and ease of understanding.
"""
import uuid
import logging

logger = logging.getLogger(__name__)

class STATUS:
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"

def generate_id(prefix: str) -> str:
    """Return a prefixed unique string e.g. 'pay_a1b2c3d4'."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"

class PaymentService:
    def __init__(self, repo):
        self.repo = repo

    def create_customer(self, name: str, email: str) -> dict:
        if not name or not name.strip() or len(name) > 100:
            raise ValueError("Name is required")
        if not isinstance(email, str) or not email or "@" not in email or "." not in email:
            raise ValueError("Invalid email")
        if self.repo.find_customer_by_email(email):
            raise ValueError("Email already exists")

        customer = {
            "id": generate_id("cus"),
            "name": name,
            "email": email,
        }
        return self.repo.save_customer(customer)

    def create_payment(self, customer_id: str, amount, currency: str) -> dict:
        if not self.repo.find_customer_by_id(customer_id):
            raise ValueError("Customer not found")
        if not isinstance(amount, int) or isinstance(amount, bool) or amount < 1:
            raise ValueError("Invalid amount")
        if not isinstance(currency, str) or len(currency) != 3:
            raise ValueError("Invalid currency")

        payment = {
            "id": generate_id("pay"),
            "customerId": customer_id,
            "amount": amount,
            "currency": currency,
            "status": STATUS.PENDING,
        }
        return self.repo.save_payment(payment)

    def capture(self, payment_id: str) -> dict:
        payment = self.repo.find_payment_by_id(payment_id)
        if not payment:
            raise ValueError("Payment not found")
            
        if payment["status"] != STATUS.PENDING:
            raise ValueError("Cannot capture")

        payment["status"] = STATUS.SUCCEEDED
        return self.repo.save_payment(payment)

    def fail(self, payment_id: str) -> dict:
        payment = self.repo.find_payment_by_id(payment_id)
        if not payment:
            raise ValueError("Payment not found")
            
        if payment["status"] != STATUS.PENDING:
            raise ValueError("Cannot fail")

        logger.warning(f"Payment {payment_id} is being marked as failed.")
        payment["status"] = STATUS.FAILED
        return self.repo.save_payment(payment)

    def refund(self, payment_id: str, amount) -> dict:
        payment = self.repo.find_payment_by_id(payment_id)
        if not payment:
            raise ValueError("Payment not found")

        if payment["status"] in [STATUS.PENDING, STATUS.FAILED]:
            raise ValueError("Cannot refund")

        existing_refunds = self.repo.find_refunds_by_payment(payment_id)
        already_refunded = sum(r["amount"] for r in existing_refunds)
        if already_refunded + amount > payment["amount"]:
            raise ValueError("Refund exceeds payment amount")

        refund = {
            "id": generate_id("ref"),
            "paymentId": payment_id,
            "amount": amount,
            "status": STATUS.SUCCEEDED,
        }
        return self.repo.save_refund(refund)

    def get_payment(self, id: str) -> dict | None:
        return self.repo.find_payment_by_id(id)

    def get_customer(self, id: str) -> dict | None:
        return self.repo.find_customer_by_id(id)

    def get_payments_for_customer(self, customer_id: str) -> list[dict]:
        return self.repo.find_payments_by_customer(customer_id)

    def get_all_payments(self) -> list[dict]:
        return list(self.repo._payments.values()) if hasattr(self.repo, '_payments') else []

    def get_refund(self, id: str) -> dict | None:
        return self.repo.find_refund_by_id(id)
