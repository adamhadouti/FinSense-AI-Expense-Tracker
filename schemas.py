from pydantic import BaseModel, Field
from typing import Optional, List, Dict

class ParagraphIn(BaseModel):
    user_id: str = Field(..., examples=["adam001"])
    year: int = Field(..., ge=2000, le=2100)
    month: int = Field(..., ge=1, le=12)
    text: str = Field(..., min_length=1)

class TransactionOut(BaseModel):
    id: str
    user_id: str
    year: int
    month: int
    amount: float
    category: str
    description: str

class GoalCreate(BaseModel):
    user_id: str
    year: int = Field(..., ge=2000, le=2100)
    month: int = Field(..., ge=1, le=12)
    category: str
    monthly_limit: float = Field(..., gt=0)

class GoalOut(BaseModel):
    key: str
    user_id: str
    year: int
    month: int
    category: str
    monthly_limit: float

class SummaryOut(BaseModel):
    user_id: str
    year: int
    month: int
    total_spent: float
    nb_transactions: int
    by_category: Dict[str, float]
    daily: List[Dict[str, float]]  # [{"day": 1, "total": 120.0}, ...]
    goals: List[GoalOut]
