import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import pickle
import json

MODEL_PATH = "trained_models/intent_model.pkl"

class MLService:
    def __init__(self):
        self.model = self.load_model()

    def load_model(self):
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, 'rb') as f:
                return pickle.load(f)
        return None

    def train(self, data: list):
        """
        data: list of dicts with {'text': ..., 'intent': ...}
        """
        if not data:
            return "No data to train on."

        df = pd.DataFrame(data)
        X = df['text']
        y = df['intent']

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer()),
            ('clf', SVC(probability=True, kernel='linear'))
        ])

        pipeline.fit(X_train, y_train)

        # Evaluation
        y_pred = pipeline.predict(X_test)
        report = classification_report(y_test, y_pred, output_dict=True)

        # Save model
        os.makedirs("trained_models", exist_ok=True)
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(pipeline, f)
        
        self.model = pipeline
        return report

    def predict(self, text):
        if self.model is None:
            return "default", 0.0
        
        probs = self.model.predict_proba([text])[0]
        max_idx = probs.argmax()
        intent = self.model.classes_[max_idx]
        confidence = probs[max_idx]
        
        return intent, confidence
