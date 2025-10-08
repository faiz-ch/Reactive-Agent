from main import run_chat_once
from typing import Any, Dict, Tuple

def chat_step(state: Dict[str, Any], user_input: str) -> Tuple[Dict[str, Any], str]:
    state, events = run_chat_once(state, user_input)
    ai_events = [e for e in events if e["type"] == "ai"]
    last_ai = ai_events[-1]["content"] if ai_events else "No response."
    return state, last_ai

