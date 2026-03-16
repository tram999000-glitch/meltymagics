from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class RestaurantBase(BaseModel):
    name: str
    description: str
    cuisine_type: str
    phone: str
    email: str
    address: str
    city: str
    postal_code: str

class RestaurantCreate(RestaurantBase):
    latitude: float
    longitude: float
    delivery_time: int
    delivery_fee: float
    minimum_order: float

class RestaurantUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    phone: Optional[str] = None
    delivery_fee: Optional[float] = None
    minimum_order: Optional[float] = None
    is_active: Optional[bool] = None

class RestaurantResponse(RestaurantBase):
    id: int
    owner_id: int
    rating: float
    total_reviews: int
    is_active: bool
    delivery_time: int
    delivery_fee: float
    minimum_order: float
    logo_url: Optional[str]
    banner_url: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class RestaurantDetail(RestaurantResponse):
    menu_items: List['MenuItemResponse'] = []

class MenuItemResponse(BaseModel):
    id: int
    name: str
    description: str
    category: str
    base_price: float
    current_price: float
    discount_percentage: float
    image_url: Optional[str]
    is_available: bool
    rating: float
    total_orders: int
    
    class Config:
        from_attributes = True