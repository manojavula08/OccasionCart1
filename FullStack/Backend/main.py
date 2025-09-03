"""
FastAPI application for the OccasionCart backend.

This module defines the API endpoints that power the frontend prototype.
It uses SQLAlchemy for persistence and returns Pydantic models for
serialization. A lightweight token system is used for authentication
demonstration purposes only.
"""

import random
import string
from datetime import datetime
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import database, models, schemas


# Create the database tables
models.Base.metadata.create_all(bind=database.engine)


def get_db():
    """Yield a new database session for each request and ensure it closes."""
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Initialise sample data if none exists. In a production system you
# wouldn't create sample data like this, but for demonstration it
# populates the database with a handful of products, a user and a
# watchlist.
def init_sample_data(db: Session) -> None:
    if db.query(models.User).first():
        return  # Data already seeded

    # Create a demo user
    user = models.User(
        username="demo",
        email="demo@example.com",
        hashed_password="password",
        full_name="Demo User",
        company_name="Demo Co",
    )
    db.add(user)
    db.flush()  # flush to generate user.id

    # Define some products
    products = [
        models.Product(
            name="Smart Fitness Trackers",
            description="Wearable devices that track fitness metrics like heart rate and steps",
            category="Health",
            location="San Francisco, CA",
            price_min=79.0,
            price_max=199.0,
            trend_score=87.0,
            demand_forecast_next_week=60.0,
            demand_forecast_next_month=80.0,
            demand_forecast_seasonal=85.0,
            ai_insight="Peak demand during university orientation week",
        ),
        models.Product(
            name="LED Plant Grow Lights",
            description="Lights that support indoor plant growth",
            category="Home & Garden",
            location="Seattle, WA",
            price_min=40.0,
            price_max=80.0,
            trend_score=75.0,
            demand_forecast_next_week=50.0,
            demand_forecast_next_month=65.0,
            demand_forecast_seasonal=70.0,
            ai_insight="Demand spikes in early spring",
        ),
        models.Product(
            name="Sustainable Water Bottles",
            description="Eco‑friendly reusable water bottles",
            category="Health",
            location="Portland, OR",
            price_min=25.0,
            price_max=45.0,
            trend_score=82.0,
            demand_forecast_next_week=55.0,
            demand_forecast_next_month=70.0,
            demand_forecast_seasonal=75.0,
            ai_insight="Increased sales during summer due to outdoor activities",
        ),
    ]
    db.add_all(products)
    db.flush()

    # Create watchlist items for the user
    watchlist_entries = [
        models.WatchlistItem(
            user_id=user.id,
            product_id=products[0].id,
            current_price=85.0,
            target_price=75.0,
            alert_type="price",
            trend_direction="up",
            change_percent="+12%",
            status="active",
        ),
        models.WatchlistItem(
            user_id=user.id,
            product_id=products[1].id,
            current_price=45.0,
            target_price=40.0,
            alert_type="trend",
            trend_direction="down",
            change_percent="-5%",
            status="triggered",
        ),
        models.WatchlistItem(
            user_id=user.id,
            product_id=products[2].id,
            current_price=32.0,
            target_price=30.0,
            alert_type="stock",
            trend_direction="up",
            change_percent="+8%",
            status="active",
        ),
    ]
    db.add_all(watchlist_entries)
    db.commit()


# Generate a random string for API keys and tokens
def random_string(length: int = 32) -> str:
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


app = FastAPI(title="OccasionCart Backend API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:9002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    """Seed the database with sample data on startup."""
    db = database.SessionLocal()
    try:
        init_sample_data(db)
    finally:
        db.close()


# Simple in‑memory store for integration toggles
integration_states = {
    "shopify": True,
    "google_ads": False,
    "facebook_ads": True,
    "slack": False,
}


@app.post("/signup", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Create a new user account."""
    existing = db.query(models.User).filter(models.User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=user.password,  # Plain text for demonstration
        full_name=user.full_name,
        company_name=user.company_name,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.post("/login")
def login(credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    """Authenticate a user and return an access token."""
    user = (
        db.query(models.User)
        .filter(models.User.username == credentials.username)
        .first()
    )
    if not user or user.hashed_password != credentials.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # Generate a fake token; in real applications use JWT or similar
    token = random_string(24)
    return {"access_token": token, "token_type": "bearer"}


@app.get("/products", response_model=List[schemas.ProductResponse])
def get_products(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    """Retrieve a paginated list of products."""
    products = db.query(models.Product).offset(skip).limit(limit).all()
    return products


@app.get("/ads", response_model=List[schemas.ProductResponse])
def get_ads(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    """Retrieve a paginated list of ads.

    For this prototype, ads are the same as products. In a real
    implementation these might come from a separate table or service.
    """
    ads = db.query(models.Product).offset(skip).limit(limit).all()
    return ads


@app.get("/ads/scan")
def scan_ads(count: int = 5, db: Session = Depends(get_db)):
    """Return a list of viral ads.

    Viral ads are simulated by selecting the top products by trend score.
    """
    products = db.query(models.Product).order_by(models.Product.trend_score.desc()).limit(count).all()
    return {"viral_ads": [schemas.ProductResponse.from_orm(p) for p in products]}


@app.get("/trending", response_model=schemas.TrendingProductsResponse)
def get_trending_products(count: int = 5, db: Session = Depends(get_db)):
    """Return the top trending products.

    Products are ordered by their trend score descending. The number
    returned can be customized via the `count` query parameter.
    """
    products = (
        db.query(models.Product)
        .order_by(models.Product.trend_score.desc())
        .limit(count)
        .all()
    )
    return {"trending_products": [schemas.ProductResponse.from_orm(p) for p in products]}


@app.get("/alerts")
def check_alerts(db: Session = Depends(get_db)):
    """Return alerts for watchlist items with triggered status."""
    alerts = []
    items = db.query(models.WatchlistItem).filter(models.WatchlistItem.status == "triggered").all()
    for item in items:
        product = item.product
        if item.alert_type == "price":
            alerts.append(f"{product.name} price alert: current ${item.current_price:.2f} (target ${item.target_price:.2f})")
        elif item.alert_type == "trend":
            alerts.append(f"{product.name} trend alert: change {item.change_percent}")
        elif item.alert_type == "stock":
            alerts.append(f"{product.name} stock alert: significant change detected")
    return {"alerts": alerts}


@app.post("/trend-score/{product_id}")
def calculate_trend_score(product_id: int, db: Session = Depends(get_db)):
    """Recalculate the trend score for a product.

    For demonstration, this simply assigns a new random trend score.
    """
    product = db.query(models.Product).get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    # Assign a new random trend score between 50 and 100
    product.trend_score = random.uniform(50.0, 100.0)
    db.commit()
    db.refresh(product)
    return {"message": "Trend score recalculated", "trend_score": product.trend_score}


@app.get("/watchlist", response_model=List[schemas.WatchlistItemResponse])
def get_watchlist(db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Retrieve the watchlist items for the given user.

    A user_id is accepted as a query parameter for demonstration. In a
    real system you would obtain the current user from the auth token.
    """
    items = db.query(models.WatchlistItem).filter(models.WatchlistItem.user_id == user_id).all()
    return items


@app.post("/watchlist", response_model=schemas.WatchlistItemResponse, status_code=201)
def add_to_watchlist(item: schemas.WatchlistItemCreate, db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Add a new item to the user's watchlist."""
    # Ensure product exists
    product = db.query(models.Product).get(item.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    watch_item = models.WatchlistItem(
        user_id=user_id,
        product_id=item.product_id,
        current_price=item.current_price,
        target_price=item.target_price,
        alert_type=item.alert_type,
        trend_direction=item.trend_direction,
        change_percent=item.change_percent,
        status=item.status,
    )
    db.add(watch_item)
    db.commit()
    db.refresh(watch_item)
    return watch_item


@app.put("/watchlist/{item_id}", response_model=schemas.WatchlistItemResponse)
def update_watchlist(item_id: int, item: schemas.WatchlistItemCreate, db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Update an existing watchlist item."""
    watch_item = (
        db.query(models.WatchlistItem)
        .filter(models.WatchlistItem.id == item_id, models.WatchlistItem.user_id == user_id)
        .first()
    )
    if not watch_item:
        raise HTTPException(status_code=404, detail="Watchlist item not found")
    for attr, value in item.dict().items():
        setattr(watch_item, attr, value)
    db.commit()
    db.refresh(watch_item)
    return watch_item


@app.delete("/watchlist/{item_id}", status_code=204)
def delete_watchlist(item_id: int, db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Remove an item from the watchlist."""
    watch_item = (
        db.query(models.WatchlistItem)
        .filter(models.WatchlistItem.id == item_id, models.WatchlistItem.user_id == user_id)
        .first()
    )
    if not watch_item:
        raise HTTPException(status_code=404, detail="Watchlist item not found")
    db.delete(watch_item)
    db.commit()
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={})


@app.get("/profile", response_model=schemas.UserResponse)
def get_profile(db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Return the current user's profile."""
    user = db.query(models.User).get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.put("/profile", response_model=schemas.UserResponse)
def update_profile(profile: schemas.UserCreate, db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Update the current user's profile.

    Note: The password field is ignored here; this endpoint updates
    full_name, company_name and email only. To change password use a
    dedicated endpoint.
    """
    user = db.query(models.User).get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.full_name = profile.full_name
    user.company_name = profile.company_name
    user.email = profile.email
    db.commit()
    db.refresh(user)
    return user


@app.get("/billing")
def get_billing(db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Return billing and subscription details.

    For demonstration, billing information is static.
    """
    return {
        "current_plan": "Growth Plan ($49/month)",
        "next_billing_date": "2024-08-15",
        "payment_method": "Visa **** **** **** 1234",
    }


@app.get("/api-keys", response_model=List[schemas.ApiKeyResponse])
def get_api_keys(db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Return all API keys for the current user."""
    keys = db.query(models.ApiKey).filter(models.ApiKey.user_id == user_id).all()
    return keys


@app.post("/api-keys", response_model=schemas.ApiKeyResponse, status_code=201)
def create_api_key(key: schemas.ApiKeyCreate, db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Create a new API key for the current user."""
    api_key = models.ApiKey(
        user_id=user_id,
        name=key.name,
        key=random_string(40),
        created_at=datetime.utcnow(),
        last_used=None,
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return api_key


@app.delete("/api-keys/{key_id}", status_code=204)
def delete_api_key(key_id: int, db: Session = Depends(get_db), user_id: Optional[int] = 1):
    """Delete an API key belonging to the current user."""
    api_key = db.query(models.ApiKey).filter(models.ApiKey.id == key_id, models.ApiKey.user_id == user_id).first()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    db.delete(api_key)
    db.commit()
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={})


@app.get("/integrations")
def get_integrations():
    """Return the state of external integrations."""
    return integration_states


@app.post("/integrations/{name}")
def toggle_integration(name: str):
    """Toggle the state of an integration.

    If the integration doesn't exist, it will be created and set to
    enabled. Returns the updated state.
    """
    current = integration_states.get(name.lower(), False)
    integration_states[name.lower()] = not current
    return {name.lower(): integration_states[name.lower()]}
