from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ChatMessage, User
from ..schemas import ChatMessageResponse, ChatSendRequest, ChatSendResponse, UserResponse
from ..services.ai_service import generate_assistant_reply

router = APIRouter()


def _not_found():
    raise HTTPException(status_code=404, detail="User not found")


@router.get("/users/{user_id}/chat", response_model=list[ChatMessageResponse])
def get_chat_history(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        _not_found()
    rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == user_id)
        .order_by(ChatMessage.created_at.asc(), ChatMessage.id.asc())
        .all()
    )
    return rows


@router.post("/users/{user_id}/chat", response_model=ChatSendResponse)
def send_chat_message(user_id: int, payload: ChatSendRequest, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        _not_found()

    text = payload.message
    user_msg = ChatMessage(user_id=user_id, role="user", content=text)
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)
    db.refresh(user)

    recent_rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == user_id)
        .order_by(desc(ChatMessage.created_at), desc(ChatMessage.id))
        .limit(12)
        .all()
    )
    recent_rows.reverse()
    recent_chat: list[tuple[str, str]] = [(m.role, m.content) for m in recent_rows]

    reply_text = generate_assistant_reply(user, recent_chat[:-1], text)

    assistant_msg = ChatMessage(user_id=user_id, role="assistant", content=reply_text)
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)
    db.refresh(user)

    return ChatSendResponse(
        user_message=user_msg,
        assistant_message=assistant_msg,
        updated_profile=UserResponse.model_validate(user),
        is_profile_complete=user.is_profile_complete,
    )
