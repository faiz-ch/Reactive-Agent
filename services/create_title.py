from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
import os
from dotenv import load_dotenv
load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.3,
)

def generate_session_title(user_prompt: str) -> str:
    """Quickly generate a 2-word session title using invoke()."""
    instruction = (
        f"Generate a short, exactly two-word descriptive title for this chat:\n"
        f"\"{user_prompt}\"\n\n"
        f"Return only the title — no quotes, punctuation, or explanation."
    )
    response = llm.invoke(instruction)
    title = response.content.strip().title()
    return title