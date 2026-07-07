from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models.response import AIResponse
from services.gemini_service import generate_ai_response


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Hello, User! Your AI app is running."
    }


@app.get("/ask", response_model=AIResponse)
def ask(question: str):

    result = generate_ai_response(question)

    return result