from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routes import auth, reservations, restaurants, payments

app = FastAPI(title="Trakshan", description="Food Dating App - Restaurant Booking & AI Insights")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(reservations.router)
app.include_router(restaurants.router)
app.include_router(payments.router)


@app.on_event("startup")
async def startup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/")
async def root():
    return {"message": "Welcome to Trakshan API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
