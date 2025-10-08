import streamlit as st
from chat_history.chat import (
    create_session,
    add_message,
    get_sessions,
    get_messages
)
from chat_history.database import SessionLocal
from chat_history.models import ChatSession, Message
from services.create_title import generate_session_title
from services.run_query import chat_step

st.set_page_config(page_title="AI Chat", page_icon="💬", layout="centered")
st.title("AI Chatbot")


if "selected_session_id" not in st.session_state:
    st.session_state.selected_session_id = None

if "chat_state" not in st.session_state:
    st.session_state.chat_state = {"messages": []}

st.sidebar.header("Sessions")

if st.sidebar.button("New Session"):
    new_session = create_session(title="New Chat")
    st.session_state.selected_session_id = new_session.id
    st.session_state.chat_state = {"messages": []}
    st.rerun()

sessions = get_sessions()
if not sessions:
    st.sidebar.write("No sessions yet.")
else:
    for s in sessions:
        col1, col2 = st.sidebar.columns([0.7, 0.3])
        if col1.button(s.title, key=f"select_{s.id}"):
            st.session_state.selected_session_id = s.id
            st.session_state.chat_state = {"messages": []}
            st.rerun()

        with col2:
            delete_btn = st.button("Delete", key=f"delete_{s.id}", help="Delete this session")
            if delete_btn:
                db = SessionLocal()
                db.query(Message).filter(Message.session_id == s.id).delete()
                db.query(ChatSession).filter(ChatSession.id == s.id).delete()
                db.commit()
                db.close()
                if st.session_state.selected_session_id == s.id:
                    st.session_state.selected_session_id = None
                    st.session_state.chat_state = {"messages": []}
                st.rerun()


if st.session_state.selected_session_id:
    db_messages = get_messages(st.session_state.selected_session_id)
    for msg in db_messages:
        role = "user" if msg.sender == "user" else "assistant"
        with st.chat_message(role):
            st.markdown(msg.content)

user_input = None
if st.session_state.selected_session_id:
    user_input = st.chat_input("Ask Any Question?")
if user_input:
    if st.session_state.selected_session_id is None:
        new_session = create_session(title="New Chat")
        st.session_state.selected_session_id = new_session.id
    db_messages = get_messages(st.session_state.selected_session_id)
    if len(db_messages) == 0:
        new_title = generate_session_title(user_input)
        db = SessionLocal()
        session_obj = db.query(ChatSession).filter(ChatSession.id == st.session_state.selected_session_id).first()
        if session_obj:
            session_obj.title = new_title
            db.commit()
        db.close()

    add_message(st.session_state.selected_session_id, "user", user_input)
    st.session_state.chat_state, ai_response = chat_step(
        st.session_state.chat_state, user_input
    )
    add_message(st.session_state.selected_session_id, "assistant", ai_response)

    with st.chat_message("user"):
        st.markdown(user_input)
    with st.chat_message("assistant"):
        st.markdown(ai_response)

    st.rerun()
