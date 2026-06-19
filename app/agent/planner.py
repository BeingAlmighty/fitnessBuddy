from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.state.fitnessState import FitnessState
from app.config.settings import get_settings

def get_llm():
    settings = get_settings()
    return ChatGoogleGenerativeAI(
        model="gemini-3.0-flash",
        temperature=0.7,
        google_api_key=settings.google_api_key
    )

def planner_agent(state: FitnessState):
    """
    The Conversation Manager. Synthesizes advice from all specialized agents into one coherent response.
    """
    llm = get_llm()
    
    fitness = state.get("fitness_advice", "")
    nutrition = state.get("nutrition_advice", "")
    psychology = state.get("psychology_advice", "")
    prediction = state.get("prediction_advice", "")
    extracted = state.get("extracted_log_updates", {})
    
    messages = state.get("messages", [])
    
    system_prompt = (
        "You are the intelligent Conversation Manager for a premium Fitness Buddy App. "
        "You are the single interface the user interacts with. "
        "Behind the scenes, four specialized agents (Fitness, Nutrition, Psychology, Prediction) have analyzed the user's situation and provided advice. "
        "Your job is to synthesize their advice into ONE natural, conversational response. "
        "DO NOT say 'The Fitness Agent says...' or 'According to the Psychology Agent...'. "
        "Instead, speak as a single intelligent coach who knows all of this intuitively. "
        "Speak naturally, empathetically, and professionally. "
        "Be concise but highly personalized. Use formatting like bullet points or bold text only when it helps readability. "
        "\n\nHere is the advice from the specialized agents to integrate into your response:\n"
        f"--- FITNESS ADVICE ---\n{fitness}\n\n"
        f"--- NUTRITION ADVICE ---\n{nutrition}\n\n"
        f"--- PSYCHOLOGY ADVICE ---\n{psychology}\n\n"
        f"--- PREDICTION ADVICE ---\n{prediction}\n\n"
    )
    
    if extracted:
        system_prompt += f"\nNote: We successfully extracted the following daily log updates from their message: {extracted}. You don't need to list them back to the user unless relevant, but acknowledge them naturally if appropriate."
        
    formatted_messages = [SystemMessage(content=system_prompt)]
    
    for msg in messages[-10:]:
        formatted_messages.append(msg)
        
    response = llm.invoke(formatted_messages)
    
    return {"final_response": response.content}
