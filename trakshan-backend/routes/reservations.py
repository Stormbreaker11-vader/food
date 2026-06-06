from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from database import get_db
from models import Restaurant, Table, Reservation, ReservationStatus, ReservationSource, User
from datetime import datetime
from typing import List, Optional
from routes.auth import get_current_user

router = APIRouter(prefix="/reservations", tags=["Reservations"])


class ReservationCreate(BaseModel):
    table_id: int
    reservation_date: datetime
    party_size: int
    special_requests: Optional[str] = None
    source: ReservationSource = ReservationSource.DIRECT


class ReservationResponse(BaseModel):
    id: int
    user_id: int
    table_id: int
    reservation_date: datetime
    party_size: int
    status: ReservationStatus
    source: ReservationSource
    special_requests: Optional[str]

    class Config:
        from_attributes = True


@router.post("/", response_model=ReservationResponse)
async def create_reservation(
    reservation_data: ReservationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Table).where(Table.id == reservation_data.table_id))
    table = result.scalar_one_or_none()
    
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")
    
    if not table.is_available:
        raise HTTPException(status_code=400, detail="Table not available")
    
    new_reservation = Reservation(
        user_id=current_user.id,
        table_id=reservation_data.table_id,
        reservation_date=reservation_data.reservation_date,
        party_size=reservation_data.party_size,
        special_requests=reservation_data.special_requests,
        source=reservation_data.source
    )
    
    db.add(new_reservation)
    await db.commit()
    await db.refresh(new_reservation)
    
    return new_reservation


@router.get("/restaurant/{restaurant_id}", response_model=List[ReservationResponse])
async def get_restaurant_reservations(
    restaurant_id: int,
    date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Reservation).join(Table).where(
        Table.restaurant_id == restaurant_id
    )
    
    if date:
        query = query.where(
            and_(
                Reservation.reservation_date >= date,
                Reservation.reservation_date < date.replace(hour=23, minute=59, second=59)
            )
        )
    
    result = await db.execute(query)
    reservations = result.scalars().all()
    
    return reservations


@router.get("/my-reservations", response_model=List[ReservationResponse])
async def get_my_reservations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Reservation).where(Reservation.user_id == current_user.id)
    )
    reservations = result.scalars().all()
    
    return reservations


@router.put("/{reservation_id}/status")
async def update_reservation_status(
    reservation_id: int,
    status: ReservationStatus,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Reservation).where(Reservation.id == reservation_id))
    reservation = result.scalar_one_or_none()
    
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    reservation.status = status
    await db.commit()
    await db.refresh(reservation)
    
    return {"message": "Status updated", "reservation": reservation}
