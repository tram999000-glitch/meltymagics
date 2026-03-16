from fastapi import APIRouter, Depends, HTTPException, status, WebSocket
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.database import get_db
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.models.promo import PromoCode
from app.models.restaurant import MenuItem, Restaurant
from app.schemas.order import OrderCreate, OrderResponse, OrderDetailResponse
from app.utils.auth import get_current_user
from app.utils.order import calculate_order_total, generate_order_number
from datetime import datetime, timedelta
import asyncio
import json
from typing import List

router = APIRouter(prefix="/api/orders", tags=["orders"])

@router.post("", response_model=OrderResponse)
def create_order(
    order_data: OrderCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Place a new order with real-time tracking"""
    
    # Verify restaurant exists
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == order_data.restaurant_id,
        Restaurant.is_active == True
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Validate items and calculate subtotal
    order_items_data = []
    subtotal = 0
    
    for item_data in order_data.items:
        menu_item = db.query(MenuItem).filter(
            MenuItem.id == item_data.menu_item_id,
            MenuItem.restaurant_id == order_data.restaurant_id,
            MenuItem.is_available == True
        ).first()
        
        if not menu_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Menu item {item_data.menu_item_id} not found"
            )
        
        item_total = menu_item.current_price * item_data.quantity
        subtotal += item_total
        order_items_data.append({
            "menu_item": menu_item,
            "quantity": item_data.quantity,
            "unit_price": menu_item.current_price,
            "total_price": item_total,
            "special_instructions": item_data.special_instructions
        })
    
    # Check minimum order value
    if subtotal < restaurant.minimum_order:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum order value is {restaurant.minimum_order}"
        )
    
    # Apply promo code if provided
    discount = 0
    promo_code_obj = None
    
    if order_data.promo_code:
        promo_code_obj = db.query(PromoCode).filter(
            PromoCode.code == order_data.promo_code,
            PromoCode.is_active == True,
            PromoCode.start_date <= datetime.utcnow(),
            PromoCode.end_date >= datetime.utcnow()
        ).first()
        
        if not promo_code_obj:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired promo code"
            )
        
        if promo_code_obj.usage_limit and promo_code_obj.usage_count >= promo_code_obj.usage_limit:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Promo code usage limit exceeded"
            )
        
        if subtotal < promo_code_obj.min_order_value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Minimum order value for this promo is {promo_code_obj.min_order_value}"
            )
        
        # Calculate discount
        if promo_code_obj.discount_type.value == "percentage":
            discount = (subtotal * promo_code_obj.discount_value) / 100
        elif promo_code_obj.discount_type.value == "fixed":
            discount = promo_code_obj.discount_value
        elif promo_code_obj.discount_type.value == "free_delivery":
            discount = restaurant.delivery_fee
        
        # Apply max discount cap
        if promo_code_obj.max_discount:
            discount = min(discount, promo_code_obj.max_discount)
        
        promo_code_obj.usage_count += 1
    
    # Calculate totals
    tax = subtotal * 0.05  # 5% tax
    total_amount = subtotal + restaurant.delivery_fee + tax - discount
    
    # Create order
    order = Order(
        order_number=generate_order_number(),
        customer_id=current_user.id,
        restaurant_id=order_data.restaurant_id,
        subtotal=subtotal,
        delivery_fee=restaurant.delivery_fee,
        tax=tax,
        discount=discount,
        total_amount=total_amount,
        promo_code_id=promo_code_obj.id if promo_code_obj else None,
        delivery_address=order_data.delivery_address,
        delivery_latitude=order_data.delivery_latitude,
        delivery_longitude=order_data.delivery_longitude,
        payment_method=order_data.payment_method,
        special_instructions=order_data.special_instructions,
        estimated_delivery_time=datetime.utcnow() + timedelta(minutes=restaurant.delivery_time)
    )
    
    db.add(order)
    db.flush()
    
    # Add order items
    for item_data in order_items_data:
        order_item = OrderItem(
            order_id=order.id,
            menu_item_id=item_data["menu_item"].id,
            quantity=item_data["quantity"],
            unit_price=item_data["unit_price"],
            total_price=item_data["total_price"],
            special_instructions=item_data["special_instructions"]
        )
        db.add(order_item)
    
    db.commit()
    db.refresh(order)
    
    return order

@router.get("/{order_id}", response_model=OrderDetailResponse)
def get_order(order_id: int, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get order details"""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    # Check authorization
    if order.customer_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    return order

@router.get("", response_model=List[OrderResponse])
def get_user_orders(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    status_filter: str = None,
    skip: int = 0,
    limit: int = 20
):
    """Get user's order history"""
    query = db.query(Order).filter(Order.customer_id == current_user.id)
    
    if status_filter:
        query = query.filter(Order.status == status_filter)
    
    orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    return orders

@router.put("/{order_id}/cancel")
def cancel_order(order_id: int, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Cancel an order"""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    if order.customer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    if order.status in [OrderStatus.DELIVERED, OrderStatus.CANCELLED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel this order"
        )
    
    order.status = OrderStatus.CANCELLED
    db.commit()
    
    return {"message": "Order cancelled successfully"}

@router.websocket("/ws/{order_id}")
async def websocket_order_tracking(websocket: WebSocket, order_id: int, db: Session = Depends(get_db)):
    """WebSocket for real-time order tracking"""
    await websocket.accept()
    
    try:
        while True:
            order = db.query(Order).filter(Order.id == order_id).first()
            
            if not order:
                await websocket.send_json({"error": "Order not found"})
                break
            
            await websocket.send_json({
                "order_id": order.id,
                "status": order.status.value,
                "estimated_delivery": order.estimated_delivery_time.isoformat(),
                "current_location": {
                    "latitude": order.delivery_latitude,
                    "longitude": order.delivery_longitude
                }
            })
            
            await asyncio.sleep(5)  # Update every 5 seconds
    
    except Exception as e:
        await websocket.send_json({"error": str(e)})
    
    finally:
        await websocket.close()