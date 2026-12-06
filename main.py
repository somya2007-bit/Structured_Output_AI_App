from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models.response import AIResponse
from services.gemini_service import generate_ai_response
from services.format_service import format_response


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


@app.get("/ask")
def ask(question: str, output_format: str = "json"):

    result = generate_ai_response(question, output_format)

    formatted_result = format_response(
        result,
        output_format
    )

    return formatted_result