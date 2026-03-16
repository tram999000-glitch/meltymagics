from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.database import get_db
from app.models.restaurant import Restaurant
from app.models.menu import MenuItem
from app.schemas.restaurant import RestaurantCreate, RestaurantResponse, RestaurantDetail, RestaurantUpdate
from app.utils.auth import get_current_user
from typing import List

router = APIRouter(prefix="/api/restaurants", tags=["restaurants"])

@router.get("", response_model=List[RestaurantResponse])
def get_restaurants(
    db: Session = Depends(get_db),
    city: str = Query(None),
    cuisine: str = Query(None),
    rating_min: float = Query(0),
    skip: int = Query(0),
    limit: int = Query(20)
):
    """Browse restaurants by city, cuisine, and rating"""
    query = db.query(Restaurant).filter(Restaurant.is_active == True)
    
    if city:
        query = query.filter(Restaurant.city.ilike(f"%{city}%"))
    
    if cuisine:
        query = query.filter(Restaurant.cuisine_type.ilike(f"%{cuisine}%"))
    
    if rating_min > 0:
        query = query.filter(Restaurant.rating >= rating_min)
    
    restaurants = query.offset(skip).limit(limit).all()
    return restaurants

@router.get("/{restaurant_id}", response_model=RestaurantDetail)
def get_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    """Get restaurant with menu items"""
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    return restaurant

@router.post("", response_model=RestaurantResponse)
def create_restaurant(
    restaurant_data: RestaurantCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new restaurant (restaurant owner only)"""
    restaurant = Restaurant(**restaurant_data.dict(), owner_id=current_user.id)
    db.add(restaurant)
    db.commit()
    db.refresh(restaurant)
    return restaurant

@router.put("/{restaurant_id}", response_model=RestaurantResponse)
def update_restaurant(
    restaurant_id: int,
    restaurant_data: RestaurantUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update restaurant (owner only)"""
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    if restaurant.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    update_data = restaurant_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(restaurant, key, value)
    
    db.commit()
    db.refresh(restaurant)
    return restaurant

@router.get("/{restaurant_id}/menu", response_model=List[dict])
def get_restaurant_menu(
    restaurant_id: int,
    db: Session = Depends(get_db),
    category: str = Query(None)
):
    """Get restaurant menu items"""
    query = db.query(MenuItem).filter(
        MenuItem.restaurant_id == restaurant_id,
        MenuItem.is_available == True
    )
    
    if category:
        query = query.filter(MenuItem.category.ilike(f"%{category}%"))
    
    items = query.all()
    
    if not items:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No menu items found"
        )
    
    return items