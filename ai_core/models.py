# models.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

class DailyLog(BaseModel):
    id: Optional[int] = None
    entry_date: date
    water_ml: int = Field(..., ge=0)
    calories: int = Field(..., ge=0)
    sleep_hours: float = Field(..., ge=0.0, le=24.0)
    exercise_minutes: int = Field(..., ge=0)
