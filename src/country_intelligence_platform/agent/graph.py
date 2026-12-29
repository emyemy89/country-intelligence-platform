"""LangGraph workflow for the travel assistant"""

from langchain_core.messages import AIMessage
from langgraph.graph import StateGraph, MessagesState, START, END

from country_intelligence_platform.agent.model import generate_response


def call_qwen(state: MessagesState):
    """Generate an assistant response using Qwen."""
    response = generate_response(state["messages"])
    return {"messages": [AIMessage(content=response)]} # AIMessage adds the response to the conversation


def build_graph():
    builder = StateGraph(MessagesState) # MessageState keeps the conversation messages
    builder.add_node("qwen", call_qwen)

    builder.add_edge(START, "qwen")
    builder.add_edge("qwen", END)

    return builder.compile()


graph = build_graph()
