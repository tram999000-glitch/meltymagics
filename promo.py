from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Restaurant(Base):
    __tablename__ = "restaurants"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    description = Column(Text)
    cuisine_type = Column(String, index=True)
    
    # Location
    latitude = Column(Float)
    longitude = Column(Float)
    address = Column(String)
    city = Column(String, index=True)
    postal_code = Column(String)
    
    # Contact
    phone = Column(String)
    email = Column(String)
    
    # Business Info
    rating = Column(Float, default=0.0)
    total_reviews = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    delivery_time = Column(Integer)  # in minutes
    delivery_fee = Column(Float)
    minimum_order = Column(Float)
    
    # Media
    logo_url = Column(String)
    banner_url = Column(String)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="restaurant")
    menu_items = relationship("MenuItem", back_populates="restaurant", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="restaurant")
    reviews = relationship("Review", back_populates="restaurant")