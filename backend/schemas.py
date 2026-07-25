from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BookCreate(BaseModel):
    name: str
    description: str = ""


class BookOut(BaseModel):
    id: int
    name: str
    description: str
    created_at: datetime

    model_config = {"from_attributes": True}


class WordOut(BaseModel):
    id: int
    book_id: int
    word: str
    phonetic: str
    chinese_meaning: str
    can_breakdown: int
    root_breakdown: str
    etymology: str
    related_words: str
    created_at: datetime

    model_config = {"from_attributes": True}


class WordStudyOut(BaseModel):
    id: int
    word: str
    chinese_meaning: str = "" 


class ProgressUpdate(BaseModel):
    status: str  # known, learning


class WordDetailOut(WordOut):
    pass


class BookWithStats(BookOut):
    total_words: int = 0
    studied_words: int = 0
    known_words: int = 0
    review_words: int = 0


class ReviewWordOut(BaseModel):
    book_id: int = 0
    book_id: int = 0
    word_id: int
    word: str
    status: str
    wrong_count: int
    last_studied_at: Optional[datetime] = None
    chinese_meaning: str

    model_config = {"from_attributes": True}


class ImportResponse(BaseModel):
    total: int
    imported: int
    failed: int
    errors: list[str]


class StatsOut(BaseModel):
    total_words: int
    new_words: int
    learning_words: int
    known_words: int
    review_words: int
    completed_percent: float
