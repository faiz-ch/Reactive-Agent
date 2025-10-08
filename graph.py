from langgraph.prebuilt import tools_condition, ToolNode
from langgraph.graph import START, StateGraph
from utils.setup import reasoner, tools, MessagesState

builder = StateGraph(MessagesState)

builder.add_node("reasoner", reasoner)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "reasoner")
builder.add_conditional_edges("reasoner", tools_condition)
builder.add_edge("tools", "reasoner")

react_graph = builder.compile()

