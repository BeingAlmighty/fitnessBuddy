from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import date, datetime

class DailyLogBase(BaseModel):
    sleep_hours: Optional[float] = Field(None, description="Hours of sleep")
    sleep_quality: Optional[str] = Field(None, description="Quality of sleep (e.g., poor, fair, good, excellent)")
    energy_level: Optional[int] = Field(None, ge=1, le=10, description="Energy level out of 10")
    stress_level: Optional[int] = Field(None, ge=1, le=10, description="Stress level out of 10")
    mood: Optional[str] = Field(None, description="Overall mood")
    workout_completed: Optional[bool] = Field(None, description="Did the user work out today?")
    workout_type: Optional[str] = Field(None, description="Type of workout (e.g., Push, Pull, Legs, Cardio, Rest)")
    workout_duration_mins: Optional[int] = Field(None, description="Duration of workout in minutes")
    workout_rpe: Optional[int] = Field(None, ge=1, le=10, description="Rate of Perceived Exertion (1-10)")
    pain_areas: Optional[List[str]] = Field(default_factory=list, description="Any areas of pain or discomfort")
    steps: Optional[int] = Field(None, description="Number of steps taken")
    water_intake_ml: Optional[int] = Field(None, description="Water intake in ml")
    calories_consumed: Optional[int] = Field(None, description="Total calories consumed")
    protein_g: Optional[int] = Field(None, description="Grams of protein consumed")
    carbs_g: Optional[int] = Field(None, description="Grams of carbs consumed")
    fats_g: Optional[int] = Field(None, description="Grams of fats consumed")
    meals_count: Optional[int] = Field(None, description="Number of meals eaten")
    notes: Optional[str] = Field(None, description="Any additional notes or context")

class DailyLogCreate(DailyLogBase):
    pass

class DailyLogUpdate(DailyLogBase):
    pass

class DailyLogResponse(DailyLogBase):
    id: str
    user_id: str
    clerk_id: str
    log_date: date
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
