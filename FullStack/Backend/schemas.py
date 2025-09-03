"""
Pydantic schemas used by FastAPI for request and response models.

The schemas define the shape of data exchanged between the client and
server. They are separate from the ORM models so that the API
representation can evolve independently of the database layer.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    username: str
    email: EmailStr


class UserCreate(UserBase):
    password: str
    full_name: Optional[str] = None
    company_name: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(UserBase):
    id: int
    full_name: Optional[str]
    company_name: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    location: Optional[str] = None
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    trend_score: Optional[float] = 0.0
    demand_forecast_next_week: Optional[float] = 0.0
    demand_forecast_next_month: Optional[float] = 0.0
    demand_forecast_seasonal: Optional[float] = 0.0
    ai_insight: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class WatchlistItemBase(BaseModel):
    product_id: int
    current_price: float
    target_price: float
    alert_type: str  # price, trend, stock
    trend_direction: str
    change_percent: str
    status: str


class WatchlistItemCreate(WatchlistItemBase):
    pass


class WatchlistItemResponse(WatchlistItemBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True


class ApiKeyBase(BaseModel):
    name: str


class ApiKeyCreate(ApiKeyBase):
    pass


class ApiKeyResponse(ApiKeyBase):
    id: int
    key: str
    created_at: datetime
    last_used: Optional[datetime]

    class Config:
        from_attributes = True


class TrendingProductsResponse(BaseModel):
    trending_products: List[ProductResponse]
