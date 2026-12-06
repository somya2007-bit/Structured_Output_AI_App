from pydantic import BaseModel
from typing import Any, Dict, List


class AIRequest(BaseModel):
    question: str
    output_format: str = "json"


class AIResponse(BaseModel):
    detected_type: str
    schema: Dict[str, str]
    data: List[Dict[str, Any]]