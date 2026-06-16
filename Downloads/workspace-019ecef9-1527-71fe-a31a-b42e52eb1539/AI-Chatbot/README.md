# AI-Powered Chatbot Application

A production-ready AI Chatbot with intent classification, sentiment analysis, NER, and a RESTful API.

## Features
- **NLP**: Preprocessing, Lemmatization, NER, Sentiment (spaCy, NLTK, TextBlob).
- **ML**: Intent Classification using Scikit-Learn SVM.
- **Backend**: FastAPI with JWT Authentication, Rate Limiting, and SQLite/MySQL support.
- **Knowledge Base**: CRUD for FAQ and Training Data.
- **History**: Conversation tracking and feedback.

## Project Structure
```
AI-Chatbot/
├── app/
│   ├── api/          # API routes and Pydantic schemas
│   ├── models/       # Database models
│   ├── services/     # NLP, ML, and Chatbot logic
│   ├── utils/        # Auth and helper functions
│   └── database/     # DB Session and configuration
├── datasets/         # Initial training data
├── trained_models/   # Saved ML models
├── tests/            # Unit and integration tests
├── main.py           # Application entry point
├── requirements.txt  # Python dependencies
└── Dockerfile        # Containerization
```

## Setup and Installation

### Local Installation
1. Clone the repository.
2. Create a virtual environment: `python -m venv venv`.
3. Activate it: `source venv/bin/activate` (or `venv\Scripts\activate` on Windows).
4. Install dependencies: `pip install -r requirements.txt`.
5. Download spaCy model: `python -m spacy download en_core_web_sm`.
6. Run the app: `uvicorn main:app --reload`.
7. Access docs at `http://127.0.0.1:8000/docs`.

### Using Docker
1. Build the image: `docker build -t ai-chatbot .`.
2. Run the container: `docker run -p 8000:8000 ai-chatbot`.

## API Endpoints
- `POST /register`: Create a new user.
- `POST /login`: Get JWT token.
- `POST /chat`: Chat with the bot.
- `POST /train`: Train the intent classifier (Admin only).
- `GET /history`: Get conversation history.
- `POST /feedback`: Submit feedback for a chat response.
- `GET /health`: Health check.

## Machine Learning Pipeline
1. Data is collected from `datasets/intents.json` and the database.
2. Text is preprocessed (lowercase, lemmatization, stop-word removal).
3. TF-IDF vectorization is applied.
4. An SVM model is trained to classify intents.
5. The model is saved to `trained_models/intent_model.pkl`.

## Advanced Enhancements
- **Voice-to-Text**: Integrate `SpeechRecognition` library.
- **LLM Integration**: Add a service to call OpenAI API for fallback responses.
- **RAG**: Use `langchain` and a vector database (like ChromaDB or FAISS) for document-based retrieval.
- **WebSocket**: Use FastAPI's `WebSocket` support for real-time chat.
- **Frontend**: A simple React or Vue.js interface to consume these APIs.
