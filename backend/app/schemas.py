from typing import Literal

from pydantic import BaseModel


class SnippetIn(BaseModel):
    content: str
    language: str = "auto"
    filename: str | None = None


class DialogueIn(BaseModel):
    snippet_id: str
    level: Literal["school", "student", "beginner"] = "student"
    mode: Literal["lines", "blocks", "analogy"] = "blocks"


class MessageIn(BaseModel):
    content: str


class FeedbackIn(BaseModel):
    rating: Literal[1, -1]
    comment: str | None = None
