from pydantic import BaseModel
from typing import List


class AIResponse(BaseModel):
    topic: str
    summary: str
    key_points: List[str]
    examples: List[str]
    difficulty: str