from langgraph.graph import StateGraph, END, START
from app.state.fitnessState import FitnessState
from app.agent.extractor import extract_daily_log
from app.agent.specialized import fitness_agent, nutrition_agent, psychology_agent, prediction_agent
from app.agent.planner import planner_agent

def build_graph():
    workflow = StateGraph(FitnessState)
    workflow.add_node("extractor", extract_daily_log)
    workflow.add_node("fitness_agent", fitness_agent)
    workflow.add_node("nutrition_agent", nutrition_agent)
    workflow.add_node("psychology_agent", psychology_agent)
    workflow.add_node("prediction_agent", prediction_agent)
    workflow.add_node("planner_agent", planner_agent)

    workflow.add_edge(START, "extractor")

    workflow.add_edge("extractor", "fitness_agent")
    workflow.add_edge("extractor", "nutrition_agent")
    workflow.add_edge("extractor", "psychology_agent")
    workflow.add_edge("extractor", "prediction_agent")

    workflow.add_edge("fitness_agent", "planner_agent")
    workflow.add_edge("nutrition_agent", "planner_agent")
    workflow.add_edge("psychology_agent", "planner_agent")
    workflow.add_edge("prediction_agent", "planner_agent")

    workflow.add_edge("planner_agent", END)

    app = workflow.compile()
    
    return app

graph_app = build_graph()
