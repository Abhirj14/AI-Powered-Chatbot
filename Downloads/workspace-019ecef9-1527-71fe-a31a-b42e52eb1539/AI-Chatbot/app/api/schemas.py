from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    role: str
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    response: str
    intent: str
    confidence: float
    entities: List[dict]
    sentiment: dict
    chat_id: int

class TrainingDataSchema(BaseModel):
    text: str
    intent: str

class FAQSchema(BaseModel):
    question: str
    answer: str

class FeedbackRequest(BaseModel):
    chat_id: int
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None
