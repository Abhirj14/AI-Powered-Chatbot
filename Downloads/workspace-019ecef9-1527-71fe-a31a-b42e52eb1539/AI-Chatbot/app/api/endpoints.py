from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt

from ..database.session import get_db
from ..models import db_models
from . import schemas
from ..utils import auth
from ..services.chatbot_service import ChatbotService
from ..services.ml_service import MLService
import os
import json

router = APIRouter()
chatbot_service = ChatbotService()
ml_service = MLService()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(db_models.User).filter(db_models.User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

@router.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(db_models.User).filter(db_models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = auth.get_password_hash(user.password)
    new_user = db_models.User(username=user.username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(db_models.User).filter(db_models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/chat", response_model=schemas.ChatResponse)
def chat(request: schemas.ChatRequest, db: Session = Depends(get_db), current_user: db_models.User = Depends(get_current_user)):
    return chatbot_service.get_response(request.query, db, user_id=current_user.id)

@router.post("/train")
def train(db: Session = Depends(get_db), current_user: db_models.User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Load training data from DB and File
    data_from_db = db.query(db_models.TrainingData).all()
    training_list = [{"text": d.text, "intent": d.intent} for d in data_from_db]
    
    # Also load from local dataset if exists
    if os.path.exists("datasets/intents.json"):
        with open("datasets/intents.json", "r") as f:
            training_list.extend(json.load(f))
            
    if not training_list:
        return {"message": "No training data found"}
        
    report = ml_service.train(training_list)
    return {"message": "Training completed", "report": report}

@router.get("/history", response_model=List[schemas.ChatResponse])
def get_history(db: Session = Depends(get_db), current_user: db_models.User = Depends(get_current_user)):
    history = db.query(db_models.ChatHistory).filter(db_models.ChatHistory.user_id == current_user.id).all()
    # Need to format history as schemas.ChatResponse compatible objects
    results = []
    for h in history:
        # Re-run NLP for entities/sentiment if not stored (though storing them is better)
        # For brevity, let's assume we just return what we have
        results.append({
            "response": h.bot_response,
            "intent": h.intent,
            "confidence": h.confidence,
            "entities": [], # In production, store these in DB
            "sentiment": {},
            "chat_id": h.id
        })
    return results

@router.post("/feedback")
def feedback(request: schemas.FeedbackRequest, db: Session = Depends(get_db), current_user: db_models.User = Depends(get_current_user)):
    new_feedback = db_models.Feedback(chat_id=request.chat_id, rating=request.rating, comment=request.comment)
    db.add(new_feedback)
    db.commit()
    return {"message": "Feedback received"}

@router.get("/health")
def health():
    return {"status": "healthy", "version": "1.0.0"}

# CRUD for FAQ
@router.post("/faqs", response_model=schemas.FAQSchema)
def create_faq(faq: schemas.FAQSchema, db: Session = Depends(get_db), current_user: db_models.User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    db_faq = db_models.FAQ(question=faq.question, answer=faq.answer)
    db.add(db_faq)
    db.commit()
    db.refresh(db_faq)
    return db_faq
