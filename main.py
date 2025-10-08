from typing import Any, List, Dict
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from graph import react_graph


def run_chat_once(state: Dict[str, Any], user_input: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
    if "messages" not in state:
        state["messages"] = []

    state["messages"].append(HumanMessage(content=user_input))

    initial_msg_count = len(state["messages"])
    last_ai_content = None
    for existing in reversed(state["messages"]):
        if isinstance(existing, AIMessage):
            last_ai_content = getattr(existing, "content", None)
            break
    events: List[Dict[str, Any]] = []

    for output in react_graph.stream(state):
        for node_name, node_value in output.items():
            new_messages = node_value["messages"][initial_msg_count:]

            for msg in new_messages:
                content_text = getattr(msg, "content", "")
                if isinstance(msg, AIMessage):
                    if content_text and content_text.strip():
                        if last_ai_content is not None and content_text.strip() == str(last_ai_content).strip():
                            continue
                        events.append({"node": node_name, "type": "ai", "content": content_text})
                        last_ai_content = content_text
                elif isinstance(msg, ToolMessage):
                    if content_text and content_text.strip():
                        tool_name = getattr(msg, "name", None)
                        events.append({
                            "node": node_name,
                            "type": "tool",
                            "content": content_text,
                            "tool_name": tool_name,
                        })

            state = node_value
            initial_msg_count = len(state["messages"])

    return state, events


def main():
    state: Dict[str, Any] = {"messages": []}

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Exiting agent. Goodbye!")
            break

        state, events = run_chat_once(state, user_input)

        for e in events:
            if e["type"] == "ai":
                print(f"Agent ({e['node']}): {e['content']}")
            else:
                tool_name = e.get("tool_name")
                label = f"Tool ({tool_name})" if tool_name else "Tool"
                print(f"{label}: {e['content']}")


if __name__ == "__main__":
    main()
