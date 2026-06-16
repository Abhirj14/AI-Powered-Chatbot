from app.database.session import SessionLocal, engine, Base
from app.models import db_models
from app.utils.auth import get_password_hash
import json
import os

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # 1. Create Admin User
    admin = db.query(db_models.User).filter(db_models.User.username == "admin").first()
    if not admin:
        admin = db_models.User(
            username="admin",
            hashed_password=get_password_hash("admin123"),
            role="admin"
        )
        db.add(admin)
        print("Admin user created.")

    # 2. Add some FAQs
    if db.query(db_models.FAQ).count() == 0:
        faqs = [
            db_models.FAQ(question="What is this bot?", answer="This is an AI-powered chatbot built with FastAPI and Scikit-learn."),
            db_models.FAQ(question="How do I train the bot?", answer="You can train the bot by calling the /train endpoint as an admin.")
        ]
        db.add_all(faqs)
        print("Sample FAQs added.")

    db.commit()
    db.close()

if __name__ == "__main__":
    seed()
