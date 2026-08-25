from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class ExpenseCreate(BaseModel):
    category_id: int
    amount: Decimal
    description: str | None = None
    expense_date: datetime


class ExpenseResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    amount: Decimal
    description: str | None = None
    expense_date: datetime
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }