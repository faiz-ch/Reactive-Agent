import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.3,
)

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

def send_email(recipient: str, subject: str, body: str) -> str:
    """
    Send an email using Gmail's SMTP server.
    
    Args:
        recipient: Email address of the recipient
        subject: Email subject line
        body: The message content
    
    Returns:
        Success or error message
    """
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = recipient
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)

        return f"Email successfully sent to {recipient} with subject: {subject}"

    except Exception as e:
        return f"Failed to send email: {str(e)}"
    

import sympy as sp
def use_calculator(expression: str) -> str:
    """
    Perform symbolic and numeric calculations using sympy.
    
    Args:
        expression: Math expression (e.g., "25*4 + sqrt(16)")
    
    Returns:
        Result of the calculation
    """
    try:
        result = sp.sympify(expression).evalf()
        return str(result)
    except Exception as e:
        return f"Calculation error: {str(e)}"


from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from utils.vectorDB import vectorstore

RAG_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""
You are a corporate analyst assistant. 
Use ONLY the provided context (which comes from the company's 10-K annual report) 
to answer the user's question. 
If the answer is not in the context, say: "I could not find this in the documents."

Context (Annual Report Excerpt):
{context}

User Question:
{question}

Answer:
"""
)

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    chain_type="stuff",
    chain_type_kwargs={"prompt": RAG_PROMPT},
    return_source_documents=True
)

def search_knowledge_base(query: str) -> str:
    """
    Retrieve answers from the company's knowledge base (10-K annual report).
    Use ONLY when the question relates to:
      - Corporate information
      - Business model & operations
      - Products & services
      - Financial performance
      - Risk factors
      - Cybersecurity practices
      - Governance, legal, or market data
      - Industry outlook or trends
    
    Example valid queries:
      - "What products does Netsol offer?"
      - "What risk factors were highlighted in the report?"
      - "Summarize the company’s financial performance in 2024."
    
    Do NOT use for general world knowledge (e.g., weather, AI news).
    """
    try:
        result = qa_chain.invoke({"query": query})
        answer = result["result"]

        sources = "\n---\n".join(
            [doc.page_content for doc in result["source_documents"]]
        )
        return f"Answer: {answer}\n\nSources:\n{sources}"
    except Exception as e:
        return f"RAG QA error: {str(e)}"


from langchain_tavily import TavilySearch
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

def web_search(query: str) -> str:
    """
    Search the web using Tavily API and return summarized raw results.
    The reasoner node will handle the natural language wrapping.
    """
    try:
        tavily = TavilySearch(
            api_key=TAVILY_API_KEY,
            max_results=3,
            search_depth="advanced",
            include_answer=True,
            include_raw_content=False
        )
        raw_results = tavily.run(query)

        # Just return the combined raw result
        return f"Search results for '{query}':\n\n{raw_results}"

    except Exception as e:
        return f"Web search error: {str(e)}"

    
tools = [send_email, use_calculator, search_knowledge_base, web_search]
llm_tools = llm.bind_tools(tools)

from langgraph.graph import MessagesState
from langchain_core.messages import SystemMessage

sys_message = SystemMessage(content="""
You are a helpful AI assistant with access to these tools:
1) send_email(recipient, subject, body) – Send emails only when explicitly asked to email.
2) use_calculator(expression) – Use for ANY arithmetic/math.
3) search_knowledge_base(query) – Use for company-specific info.
4) web_search(query) – Use for general or current info.

Routing policy:
- Always pick the correct tool.
- After any tool call, return to the reasoner to generate the final user-facing answer.

Very important:
- When reasoning after a tool call, DO NOT repeat greetings or previous conversation.
- Only refer to the **latest tool result**, and **give a concise, direct answer** (e.g., “The result is 6.” for calculator, “Email sent successfully.” for email).
- Do not restate earlier responses or introduce unrelated content.
- NEVER emit empty responses. If no content, say "I couldn't find relevant information."
""")


def reasoner(state: MessagesState):
    response = llm_tools.invoke([sys_message] + state["messages"])
    return {"messages": state["messages"] + [response]}
