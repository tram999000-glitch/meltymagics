from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class OrderItemCreate(BaseModel):
    menu_item_id: int
    quantity: int
    special_instructions: Optional[str] = None

class OrderCreate(BaseModel):
    restaurant_id: int
    items: List[OrderItemCreate]
    delivery_address: str
    delivery_latitude: float
    delivery_longitude: float
    payment_method: str
    promo_code: Optional[str] = None
    special_instructions: Optional[str] = None

class OrderItemResponse(BaseModel):
    id: int
    menu_item_id: int
    quantity: int
    unit_price: float
    total_price: float
    
    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    order_number: str
    customer_id: int
    restaurant_id: int
    subtotal: float
    delivery_fee: float
    tax: float
    discount: float
    total_amount: float
    status: str
    payment_status: str
    payment_method: str
    delivery_address: str
    estimated_delivery_time: datetime
    actual_delivery_time: Optional[datetime]
    items: List[OrderItemResponse]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class OrderDetailResponse(OrderResponse):
    restaurant: Optional[dict] = None
    customer: Optional[dict] = None
    delivery_rating: Optional[float] = None
    food_rating: Optional[float] = None