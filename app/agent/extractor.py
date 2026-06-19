from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field
from typing import Optional, List
from app.state.fitnessState import FitnessState
from app.config.settings import get_settings

class LogExtraction(BaseModel):
    sleep_hours: Optional[float] = Field(None, description="Hours of sleep extracted from the text")
    sleep_quality: Optional[str] = Field(None, description="Quality of sleep (e.g., poor, fair, good, excellent)")
    energy_level: Optional[int] = Field(None, description="Energy level out of 10")
    stress_level: Optional[int] = Field(None, description="Stress level out of 10")
    mood: Optional[str] = Field(None, description="Overall mood")
    workout_completed: Optional[bool] = Field(None, description="Did the user work out today? True or False")
    workout_type: Optional[str] = Field(None, description="Type of workout (e.g., Push, Pull, Legs, Cardio, Rest)")
    workout_duration_mins: Optional[int] = Field(None, description="Duration of workout in minutes")
    workout_rpe: Optional[int] = Field(None, description="Rate of Perceived Exertion (1-10)")
    pain_areas: Optional[List[str]] = Field(None, description="Any areas of pain or discomfort mentioned")
    steps: Optional[int] = Field(None, description="Number of steps taken")
    water_intake_ml: Optional[int] = Field(None, description="Water intake in ml")
    calories_consumed: Optional[int] = Field(None, description="Total calories consumed")
    protein_g: Optional[int] = Field(None, description="Grams of protein consumed")
    carbs_g: Optional[int] = Field(None, description="Grams of carbs consumed")
    fats_g: Optional[int] = Field(None, description="Grams of fats consumed")
    meals_count: Optional[int] = Field(None, description="Number of meals eaten")
    notes: Optional[str] = Field(None, description="Any additional context or notes to append")

def get_llm():
    settings = get_settings()
    return ChatGoogleGenerativeAI(
        model="gemini-3.0-flash",
        temperature=0,
        google_api_key=settings.google_api_key
    )

def extract_daily_log(state: FitnessState):
    """
    Analyzes the latest user message and extracts structured daily log information.
    """
    messages = state.get("messages", [])
    if not messages:
        return {"extracted_log_updates": None}
    
    last_message = messages[-1]
    if last_message.type != "human":
        return {"extracted_log_updates": None}
    
    llm = get_llm()
    structured_llm = llm.with_structured_output(LogExtraction)
    
    system_prompt = (
        "You are an information extraction assistant for a fitness application. "
        "Your job is to read the user's latest message and extract any relevant daily log metrics. "
        "Only extract data that is explicitly mentioned or clearly implied. "
        "If a field is not mentioned, leave it null."
    )
    
    try:
        extraction_result = structured_llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=last_message.content)
        ])
        extracted_data = extraction_result.model_dump(exclude_none=True)
        return {"extracted_log_updates": extracted_data if extracted_data else None}
    except Exception as e:
        # Fallback if parsing fails
        print(f"Extraction failed: {e}")
        return {"extracted_log_updates": None}
