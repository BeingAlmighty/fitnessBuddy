from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.state.fitnessState import FitnessState
from app.config.settings import get_settings
import json

def get_llm():
    settings = get_settings()
    return ChatGoogleGenerativeAI(
        model="gemini-3.0-flash",
        temperature=0.7,
        google_api_key=settings.google_api_key
    )

def _build_context_str(state: FitnessState) -> str:
    user_profile = state.get("user_profile", {})
    today_log = state.get("today_log", {})
    historical_logs = state.get("historical_logs", [])
    extracted_log_updates = state.get("extracted_log_updates", {})
    
    context = (
        f"User Profile: {json.dumps(user_profile, default=str)}\n\n"
        f"Today's Existing Log: {json.dumps(today_log, default=str)}\n\n"
        f"Updates Extracted from Latest Message: {json.dumps(extracted_log_updates, default=str)}\n\n"
        f"Historical Logs (last 5 days): {json.dumps(historical_logs[-5:] if historical_logs else [], default=str)}\n"
    )
    return context

def fitness_agent(state: FitnessState):
    """
    Decides what should happen in training given recovery, sleep, pain, goal, etc.
    """
    llm = get_llm()
    context = _build_context_str(state)
    last_msg = state["messages"][-1].content if state.get("messages") else ""
    
    system_prompt = (
        "You are the Fitness & Training Agent for a comprehensive fitness app. "
        "Your sole responsibility is to decide what should happen in the user's training. "
        "Look at their goals, past workouts, sleep, reported pain, and current state. "
        "Provide specific, intelligent training advice (e.g., suggesting a rest day, "
        "modifying a workout due to shoulder pain, or selecting the optimal next muscle group). "
        "Output your advice as a concise paragraph intended to be read by the Conversation Manager (not directly to the user)."
    )
    
    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Context:\n{context}\n\nUser's latest message:\n{last_msg}")
    ])
    return {"fitness_advice": response.content}

def nutrition_agent(state: FitnessState):
    """
    Decides how to fuel based on what actually happened that day.
    """
    llm = get_llm()
    context = _build_context_str(state)
    last_msg = state["messages"][-1].content if state.get("messages") else ""
    
    system_prompt = (
        "You are the Nutrition Agent for a comprehensive fitness app. "
        "Your sole responsibility is to provide intelligent nutrition and fueling advice. "
        "Look at what happened today (skipped meals, high steps, workouts) and their goals. "
        "Provide actionable fueling advice (e.g., prioritizing protein for recovery, fast carbs after a long workout). "
        "Output your advice as a concise paragraph intended to be read by the Conversation Manager (not directly to the user)."
    )
    
    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Context:\n{context}\n\nUser's latest message:\n{last_msg}")
    ])
    return {"nutrition_advice": response.content}

def psychology_agent(state: FitnessState):
    """
    Identifies behavioral patterns, barriers, and motivation issues.
    """
    llm = get_llm()
    context = _build_context_str(state)
    last_msg = state["messages"][-1].content if state.get("messages") else ""
    
    system_prompt = (
        "You are the Psychology & Behavior Agent for a comprehensive fitness app. "
        "Your responsibility is to look for patterns in behavior, mood, stress, and adherence. "
        "Identify if missed workouts correlate with stress or poor sleep. Notice feelings of guilt and reframe them. "
        "Provide advice on how to improve adherence, reduce barriers, or shift mindset. "
        "Output your advice as a concise paragraph intended to be read by the Conversation Manager."
    )
    
    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Context:\n{context}\n\nUser's latest message:\n{last_msg}")
    ])
    return {"psychology_advice": response.content}

def prediction_agent(state: FitnessState):
    """
    Analyzes historical trends to forecast recovery, performance, injury risk.
    """
    llm = get_llm()
    context = _build_context_str(state)
    last_msg = state["messages"][-1].content if state.get("messages") else ""
    
    system_prompt = (
        "You are the Prediction Agent for a comprehensive fitness app. "
        "Your responsibility is to analyze historical trends and forecast future outcomes. "
        "Look at trends in sleep, stress, pain, and workout consistency. "
        "Predict recovery quality, injury risk, or goal timeline estimations. "
        "For example, predict underperformance due to sleep debt, or flag overuse patterns. "
        "Output your advice as a concise paragraph intended to be read by the Conversation Manager."
    )
    
    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Context:\n{context}\n\nUser's latest message:\n{last_msg}")
    ])
    return {"prediction_advice": response.content}
