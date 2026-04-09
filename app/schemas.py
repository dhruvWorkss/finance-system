from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models import Role, TransactionType


# ── Auth ──────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6)


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── User ──────────────────────────────────────────────

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: Role
    created_at: datetime

    model_config = {"from_attributes": True}


class RoleUpdate(BaseModel):
    role: Role


# ── Transaction ──────────────────────────────────────

class TransactionCreate(BaseModel):
    amount: float = Field(gt=0)
    type: TransactionType
    category: str = Field(min_length=1, max_length=50)
    date: date
    description: Optional[str] = Field(default=None, max_length=255)


class TransactionUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    type: Optional[TransactionType] = None
    category: Optional[str] = Field(default=None, min_length=1, max_length=50)
    date: Optional[date] = None
    description: Optional[str] = Field(default=None, max_length=255)


class TransactionOut(BaseModel):
    id: int
    user_id: int
    amount: float
    type: TransactionType
    category: str
    date: date
    description: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Analytics ─────────────────────────────────────────

class SummaryOut(BaseModel):
    total_income: float
    total_expenses: float
    balance: float
    record_count: int


class CategoryBreakdown(BaseModel):
    category: str
    total: float
    count: int


class MonthlyTotal(BaseModel):
    month: str
    income: float
    expenses: float
    net: float
