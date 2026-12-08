from pydantic import BaseModel, Field
from typing import Optional, List


# -----------------------------
# 2. DTO для запросов предложений
# -----------------------------
class SentencesQuizRequest(BaseModel):
    level: str
    source_lang: str
    interface_lang: str



class SentencesQuizResponse(BaseModel):
    template: str
    answers: dict[str, list[str]]
    replacements: dict[str, str]
    explanation: str
