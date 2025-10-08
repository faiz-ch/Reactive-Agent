from chat_history.database import SessionLocal, engine
from chat_history.models import Base, ChatSession, Message

Base.metadata.create_all(bind=engine)

def create_session(title="New Session"):
    db = SessionLocal()
    session = ChatSession(title=title)
    db.add(session)
    db.commit()
    db.refresh(session)
    db.close()
    return session

def add_message(session_id, sender, content):
    db = SessionLocal()
    message = Message(session_id=session_id, sender=sender, content=content)
    db.add(message)
    db.commit()
    db.refresh(message)
    db.close()
    return message

def get_sessions():
    db = SessionLocal()
    sessions = db.query(ChatSession).order_by(ChatSession.created_at.desc()).all()
    db.close()
    return sessions

def get_messages(session_id):
    db = SessionLocal()
    messages = (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.created_at.asc())
        .all()
    )
    db.close()
    return messages
