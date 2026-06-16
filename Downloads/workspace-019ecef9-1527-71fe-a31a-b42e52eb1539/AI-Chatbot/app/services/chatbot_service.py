from .nlp_service import NLPService
from .ml_service import MLService
from ..models.db_models import FAQ, ChatHistory
from sqlalchemy.orm import Session
import random

class ChatbotService:
    def __init__(self):
        self.nlp = NLPService()
        self.ml = MLService()
        
        self.responses = {
            "greeting": ["Hello! How can I help you today?", "Hi there!", "Greetings! How can I assist?"],
            "goodbye": ["Goodbye!", "See you later!", "Have a great day!"],
            "bot_info": ["I am an AI-powered chatbot designed to help you with your queries.", "I'm your virtual assistant."],
            "help": ["Sure, I can help. You can ask me FAQs or just chat.", "I'm here to assist. What do you need help with?"],
            "smalltalk": ["I'm doing well, thank you for asking!", "I'm just a bunch of code, but I'm feeling great!"],
            "thanks": ["You're welcome!", "Anytime!", "Glad I could help!"],
            "fallback": ["I'm sorry, I didn't quite understand that. Could you rephrase?", "I'm not sure I follow. Can you provide more details?"]
        }

    def get_response(self, user_query: str, db: Session, user_id: int = None):
        # 1. Preprocess
        clean_text = self.nlp.preprocess(user_query)
        
        # 2. Extract Entities & Sentiment
        entities = self.nlp.get_entities(user_query)
        sentiment = self.nlp.get_sentiment(user_query)
        
        # 3. Intent Classification
        intent, confidence = self.ml.predict(clean_text)
        
        # 4. Logic for response
        response_text = ""
        
        # Threshold check
        if confidence < 0.3:
            intent = "fallback"

        # Check Knowledge Base (FAQ) first for high priority
        faq_match = db.query(FAQ).filter(FAQ.question.contains(user_query)).first()
        if faq_match:
            response_text = faq_match.answer
        elif intent in self.responses:
            response_text = random.choice(self.responses[intent])
        else:
            response_text = random.choice(self.responses["fallback"])

        # 5. Store History
        history = ChatHistory(
            user_id=user_id,
            user_query=user_query,
            bot_response=response_text,
            intent=intent,
            confidence=float(confidence)
        )
        db.add(history)
        db.commit()
        db.refresh(history)

        return {
            "response": response_text,
            "intent": intent,
            "confidence": confidence,
            "entities": entities,
            "sentiment": sentiment,
            "chat_id": history.id
        }
