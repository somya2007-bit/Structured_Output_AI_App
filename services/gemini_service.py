from google import genai
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_ai_response(question: str):

    prompt = f"""
    You are an expert AI tutor and assistant.
Explain concepts clearly, accurately, and in a beginner-friendly way.
Adjust the difficulty according to the user's question.

    Answer the question and return ONLY valid JSON.

    Follow this structure:

    {{
        "topic": "string",
        "summary": "string",
        "key_points": ["string"],
        "examples": ["string"],
        "difficulty": "string"
    }}

    Question:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    try:
        return json.loads(response.text)

    except json.JSONDecodeError:
        return {
            "topic": "Error",
            "summary": "AI returned an invalid response format.",
            "key_points": [],
            "examples": [],
            "difficulty": "Unknown"
        }