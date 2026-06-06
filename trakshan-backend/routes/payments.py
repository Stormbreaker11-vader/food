from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database import get_db
from models import Payment, Reservation
from models import User
from routes.auth import get_current_user
from typing import List

router = APIRouter(prefix="/payments", tags=["Payments"])


class PaymentCreate(BaseModel):
    reservation_id: int
    amount: float
    payment_method: str
    split_details: dict = None


class PaymentResponse(BaseModel):
    id: int
    reservation_id: int
    user_id: int
    amount: float
    status: str
    payment_method: str

    class Config:
        from_attributes = True


@router.post("/", response_model=PaymentResponse)
async def create_payment(
    payment_data: PaymentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Reservation).where(Reservation.id == payment_data.reservation_id)
    )
    reservation = result.scalar_one_or_none()
    
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    new_payment = Payment(
        reservation_id=payment_data.reservation_id,
        user_id=current_user.id,
        amount=payment_data.amount,
        payment_method=payment_data.payment_method,
        split_details=str(payment_data.split_details) if payment_data.split_details else None
    )
    
    db.add(new_payment)
    await db.commit()
    await db.refresh(new_payment)
    
    return new_payment


@router.get("/reservation/{reservation_id}", response_model=List[PaymentResponse])
async def get_reservation_payments(reservation_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Payment).where(Payment.reservation_id == reservation_id)
    )
    payments = result.scalars().all()
    return payments


@router.get("/my-payments", response_model=List[PaymentResponse])
async def get_my_payments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Payment).where(Payment.user_id == current_user.id)
    )
    payments = result.scalars().all()
    return payments
