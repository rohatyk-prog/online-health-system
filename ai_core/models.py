from datetime import date
from pydantic import BaseModel, Field, field_validator


class DailyLog(BaseModel):
    entry_date: date
    water_ml: int = Field(ge=0, le=20000)
    calories: int = Field(ge=0, le=15000)
    sleep_hours: float = Field(ge=0, le=24)
    exercise_minutes: int = Field(ge=0, le=1440)
    exercise_type: str = "walking"

    @field_validator("entry_date")
    @classmethod
    def check_not_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("Gelecek bir tarih için kayıt oluşturulamaz.")
        return value

    @field_validator("exercise_type")
    @classmethod
    def clean_exercise_type(cls, value: str) -> str:
        cleaned = (value or "walking").strip()
        return cleaned if cleaned else "walking"