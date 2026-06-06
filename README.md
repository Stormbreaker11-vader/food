# Trakshan - Food Dating App

## Architecture

### Backend (FastAPI)
- **Auth**: JWT-based authentication with bcrypt password hashing
- **Database**: PostgreSQL with async SQLAlchemy
- **Cache**: Redis for session management
- **Real-time**: WebSockets for live seat status updates

### Mobile (React Native + Expo)
- **Navigation**: React Navigation Stack
- **Maps**: react-native-maps for GPS/location
- **State**: AsyncStorage for token persistence
- **API**: Axios with interceptors

## Features

✅ **Authentication** - Register/Login with JWT
✅ **Restaurant Discovery** - Map view + list with AI insights
✅ **Table Booking** - Real-time availability, Zomato/Swiggy integration
✅ **Payment Split** - Splitwise-style payment management
✅ **AI Insights** - Restaurant recommendations and analytics

## Quick Start

### Backend
```bash
cd trakshan-backend
cp .env.example .env
docker-compose up -d
pip install -r requirements.txt
uvicorn main:app --reload
```

### Mobile
```bash
cd trakshan-mobile
npm install
npx expo start
# Press 'a' for Android APK build
```

## API Endpoints

- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /restaurants/` - List all restaurants
- `GET /restaurants/{id}` - Get restaurant details
- `GET /restaurants/{id}/tables` - Get available tables
- `GET /restaurants/{id}/ai-insights` - Get AI recommendations
- `POST /reservations/` - Book a table
- `GET /reservations/my-reservations` - View my bookings
- `POST /payments/` - Create payment/split bill

## Build Android APK

```bash
cd trakshan-mobile
npx expo build:android
# or for newer Expo:
npx expo run:android --variant release
```
