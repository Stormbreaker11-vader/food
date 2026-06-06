from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database import get_db
from models import Restaurant, Table, AIInsight
from typing import List, Optional

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])


class RestaurantResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    address: str
    latitude: Optional[float]
    longitude: Optional[float]
    cuisine_type: Optional[str]
    price_range: Optional[str]
    rating: float

    class Config:
        from_attributes = True


@router.get("/", response_model=List[RestaurantResponse])
async def get_restaurants(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Restaurant).offset(skip).limit(limit))
    restaurants = result.scalars().all()
    return restaurants


@router.get("/{restaurant_id}", response_model=RestaurantResponse)
async def get_restaurant(restaurant_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Restaurant).where(Restaurant.id == restaurant_id))
    restaurant = result.scalar_one_or_none()
    
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    return restaurant


@router.get("/{restaurant_id}/tables")
async def get_restaurant_tables(restaurant_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Table).where(Table.restaurant_id == restaurant_id))
    tables = result.scalars().all()
    return tables


@router.get("/{restaurant_id}/ai-insights")
async def get_ai_insights(restaurant_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AIInsight).where(AIInsight.restaurant_id == restaurant_id)
    )
    insights = result.scalars().all()
    return insights
