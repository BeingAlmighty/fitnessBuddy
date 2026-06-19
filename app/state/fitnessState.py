from typing import TypedDict, Annotated, List, Optional, Any
from langchain_core.messages import BaseMessage
from operator import add

class FitnessState(TypedDict):
    messages: Annotated[List[BaseMessage], add]
    user_id: str
    clerk_id: str
    user_profile: dict
    today_log: Optional[dict]
    historical_logs: List[dict]
    
    extracted_log_updates: Optional[dict]
    fitness_advice: Optional[str]
    nutrition_advice: Optional[str]
    psychology_advice: Optional[str]
    prediction_advice: Optional[str]
    
    final_response: Optional[str]