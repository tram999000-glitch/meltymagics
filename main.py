from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.order import Order, PaymentStatus
from app.utils.auth import get_current_user
from app.config import settings
import stripe
import razorpay

router = APIRouter(prefix="/api/payments", tags=["payments"])

# Initialize payment gateways
stripe.api_key = settings.STRIPE_API_KEY
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

@router.post("/process/{order_id}")
def process_payment(
    order_id: int,
    payment_data: dict,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Process payment using multiple gateways"""
    
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    if order.customer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    try:
        payment_method = order.payment_method.lower()
        
        if payment_method == "card":
            # Stripe Card Payment
            intent = stripe.PaymentIntent.create(
                amount=int(order.total_amount * 100),
                currency="usd",
                metadata={"order_id": order_id}
            )
            
            return {
                "client_secret": intent.client_secret,
                "gateway": "stripe"
            }
        
        elif payment_method == "upi":
            # Razorpay UPI Payment
            payment_order = razorpay_client.order.create({
                "amount": int(order.total_amount * 100),
                "currency": "INR",
                "receipt": f"order_{order_id}"
            })
            
            return {
                "order_id": payment_order["id"],
                "gateway": "razorpay"
            }
        
        elif payment_method == "wallet":
            # Wallet Payment
            # Deduct from user wallet (implement wallet logic)
            order.payment_status = PaymentStatus.COMPLETED
            db.commit()
            
            return {"message": "Payment successful"}
        
        elif payment_method == "cash":
            # Cash on Delivery
            order.payment_status = PaymentStatus.PENDING
            db.commit()
            
            return {"message": "Order placed. Pay on delivery"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/verify/{order_id}")
def verify_payment(
    order_id: int,
    verification_data: dict,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verify payment completion"""
    
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    try:
        if order.payment_method.lower() == "card":
            intent = stripe.PaymentIntent.retrieve(verification_data["payment_intent"])
            
            if intent.status == "succeeded":
                order.payment_status = PaymentStatus.COMPLETED
                db.commit()
                return {"message": "Payment verified"}
        
        elif order.payment_method.lower() == "upi":
            payment = razorpay_client.payment.fetch(verification_data["payment_id"])
            
            if payment["status"] == "captured":
                order.payment_status = PaymentStatus.COMPLETED
                db.commit()
                return {"message": "Payment verified"}
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/wallet/balance")
def get_wallet_balance(current_user = Depends(get_current_user)):
    """Get user's wallet balance"""
    # Implement wallet logic
    return {"balance": 0.0}