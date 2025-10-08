# Reactive Agent

A Python-based LangGraph-powered AI assistant with tool-augmented reasoning, Streamlit chat UI with persistent session history, and optional Retrieval-Augmented Generation (RAG) over a MongoDB Atlas Vector Search index.

## Features
- Tool-using agent built with LangGraph (reasoning + tools loop)
- Streamlit chat UI with multi-session management and SQLite history
- CLI chat runner for terminal use
- RAG: MongoDB Atlas Vector Search + Google Generative AI embeddings
- Built-in tools:
  - Email sender (Gmail SMTP)
  - Calculator (SymPy)
  - Knowledge base search (MongoDB Atlas VectorSearch)
  - Web search (Tavily)

## Tech Stack
- Python 3.11+
- LangGraph, LangChain, Google Generative AI
- Streamlit
- SQLAlchemy (SQLite for chat history)
- MongoDB Atlas (Vector Search)
- SymPy

## Project Structure
```text
reactive-agent/
├─ app.py                    # Streamlit UI
├─ main.py                   # CLI chat loop and run_chat_once
├─ graph.py                  # LangGraph definition
├─ utils/
│  ├─ setup.py               # LLM, tools, system prompt, reasoner
│  └─ vectorDB.py            # MongoDB Atlas Vector Search + embeddings
├─ services/
│  ├─ create_title.py        # Generates 2-word session titles
│  └─ run_query.py           # Bridges CLI loop for Streamlit
├─ chat_history/
│  ├─ chat.py                # CRUD helpers for sessions/messages
│  ├─ database.py            # SQLAlchemy engine/session
│  └─ models.py              # ORM models (ChatSession, Message)
├─ chat_history.db           # SQLite DB (created at runtime)
├─ pyproject.toml            # Poetry config (optional)
├─ requirement.txt           # Pip requirements (alternative)
└─ README.md
```

## Prerequisites
- Python 3.11+
- MongoDB Atlas cluster (if using RAG)
- Google API key (Gemini)
- Tavily API key (web search)
- Gmail account/app password for SMTP (optional, for email tool)

## Installation
You can use either Poetry or pip. Choose one approach.

### Option A: Poetry
```bash
# from the project root
poetry install
poetry run python -V  # should be 3.11+
```

### Option B: Pip + venv
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell
pip install -r requirement.txt
```

## Environment Variables
Create a `.env` file in the project root with the following variables:
```env
# LLM / Tools
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key

# Email (optional, for send_email tool)
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password

# MongoDB Atlas Vector Search (RAG)
MONGO_URI=your_mongodb_atlas_connection_string
DB_NAME=your_db_name
COLLECTION_NAME=your_collection
INDEX_NAME=your_vector_index
```
Notes:
- RAG is optional but the code imports `utils.vectorDB`. If you do not plan to use RAG, either supply the Mongo env values or remove RAG usage where appropriate.
- For Gmail SMTP, set up an App Password if using 2FA.

## Running

### Streamlit App (recommended)
```bash
# Poetry
poetry run streamlit run app.py

# Or pip/venv
streamlit run app.py
```
This launches an AI chat UI with session list and message history. Click “New Session” to start, then chat in the input box.

### CLI Chat (terminal)
```bash
# Poetry
poetry run python main.py

# Or pip/venv
python main.py
```
Type your prompt; type `exit`/`quit` to leave.

## How It Works
- `graph.py`: Builds a LangGraph with two nodes: `reasoner` and `tools`. The `reasoner` runs the LLM with tool bindings; `tools` executes selected tool calls.
- `utils/setup.py`:
  - Defines the LLM (Gemini 2.5 Flash Lite) and binds tools: `send_email`, `use_calculator`, `search_knowledge_base`, `web_search`.
  - Provides a system message with routing policy to choose correct tools and produce concise final responses.
  - Exposes `reasoner` function consumed by the graph.
- `services/run_query.py`: Wraps the CLI step (`run_chat_once`) for the Streamlit app, returning the last AI message.
- `services/create_title.py`: Generates a 2‑word title for the first message in a session.
- `chat_history/*`: SQLite-backed session and message persistence using SQLAlchemy.
- `utils/vectorDB.py`: Configures MongoDB Atlas Vector Search with Google embeddings (`models/text-embedding-004`).

## Data Persistence
- Chat history is stored in `chat_history.db` (SQLite). Removing the file deletes all sessions.
- Vector data lives in MongoDB Atlas in the specified `DB_NAME.COLLECTION_NAME`, with `INDEX_NAME` configured for vector search.

## Troubleshooting
- Missing API keys: Ensure `.env` is present and loaded; check variable names.
- RAG connectivity: Verify `MONGO_URI` and that your IP is whitelisted in Atlas. Ensure the collection has the specified `INDEX_NAME` and compatible schema.
- Gmail SMTP auth: Use an App Password and `EMAIL_ADDRESS` matches the authenticated account.
- Streamlit not launching: Confirm `streamlit` is installed and run from the project root.

## Security
- Do not commit your `.env` or secrets.
- Consider rate limits and cost management for external APIs.

## License
MIT (or add your preferred license).

## Acknowledgements
- LangGraph, LangChain, Google Generative AI, MongoDB Atlas, Tavily, Streamlit.
