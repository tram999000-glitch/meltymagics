from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY = "ready"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class PaymentMethod(str, enum.Enum):
    CARD = "card"
    UPI = "upi"
    WALLET = "wallet"
    CASH = "cash"

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"))
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))
    delivery_agent_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Amounts
    subtotal = Column(Float)
    delivery_fee = Column(Float)
    tax = Column(Float)
    discount = Column(Float, default=0.0)
    total_amount = Column(Float)
    
    # Promo Code
    promo_code_id = Column(Integer, ForeignKey("promo_codes.id"), nullable=True)
    
    # Delivery
    delivery_address = Column(String)
    delivery_latitude = Column(Float)
    delivery_longitude = Column(Float)
    estimated_delivery_time = Column(DateTime)
    actual_delivery_time = Column(DateTime, nullable=True)
    
    # Status
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING, index=True)
    payment_status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING)
    payment_method = Column(SQLEnum(PaymentMethod))
    
    # Notes
    special_instructions = Column(Text, nullable=True)
    cancellation_reason = Column(String, nullable=True)
    
    # Ratings
    delivery_rating = Column(Float, nullable=True)
    food_rating = Column(Float, nullable=True)
    delivery_review = Column(Text, nullable=True)
    food_review = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    customer = relationship("User", foreign_keys=[customer_id], back_populates="orders")
    restaurant = relationship("Restaurant", back_populates="orders")
    delivery_agent = relationship("User", foreign_keys=[delivery_agent_id])
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    promo_code = relationship("PromoCode", back_populates="orders")

class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    menu_item_id = Column(Integer, ForeignKey("menu_items.id"))
    
    quantity = Column(Integer)
    unit_price = Column(Float)
    total_price = Column(Float)
    
    # Customization
    special_instructions = Column(Text, nullable=True)
    
    # Relationships
    order = relationship("Order", back_populates="items")
    menu_item = relationship("MenuItem", back_populates="order_items")