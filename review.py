from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class MenuItem(Base):
    __tablename__ = "menu_items"
    
    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))
    name = Column(String, index=True)
    description = Column(Text)
    category = Column(String, index=True)
    
    # Pricing
    base_price = Column(Float)
    current_price = Column(Float)
    discount_percentage = Column(Float, default=0.0)
    
    # Media
    image_url = Column(String)
    
    # Availability
    is_available = Column(Boolean, default=True)
    preparation_time = Column(Integer)  # in minutes
    
    # Ratings
    rating = Column(Float, default=0.0)
    total_orders = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    restaurant = relationship("Restaurant", back_populates="menu_items")
    order_items = relationship("OrderItem", back_populates="menu_item")

class MenuSpecial(Base):
    __tablename__ = "menu_specials"
    
    id = Column(Integer, primary_key=True, index=True)
    menu_item_id = Column(Integer, ForeignKey("menu_items.id"))
    title = Column(String)
    description = Column(Text)
    discount_type = Column(String)  # percentage, fixed, bogo
    discount_value = Column(Float)
    
    # Validity
    is_active = Column(Boolean, default=True)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)