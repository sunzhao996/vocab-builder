from sqlalchemy import Column, Integer, String, Text, ForeignKey, TIMESTAMP, func
from database import Base


class WordBook(Base):
    __tablename__ = "word_books"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, default="")
    created_at = Column(TIMESTAMP, server_default=func.now())


class Word(Base):
    __tablename__ = "words"
    id = Column(Integer, primary_key=True, autoincrement=True)
    book_id = Column(Integer, ForeignKey("word_books.id"), nullable=False)
    word = Column(String(100), nullable=False)
    phonetic = Column(String(200), default="")
    chinese_meaning = Column(Text, default="")
    can_breakdown = Column(Integer, default=0)
    root_breakdown = Column(Text, default="")
    etymology = Column(Text, default="")
    related_words = Column(Text, default="")
    created_at = Column(TIMESTAMP, server_default=func.now())


class StudyProgress(Base):
    __tablename__ = "study_progress"
    id = Column(Integer, primary_key=True, autoincrement=True)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False, unique=True)
    status = Column(String(20), default="new")
    wrong_count = Column(Integer, default=0)
    last_studied_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
class DifficultWord(Base):
    __tablename__ = "difficult_words"
    id = Column(Integer, primary_key=True, autoincrement=True)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False, unique=True)
    added_at = Column(TIMESTAMP, server_default=func.now())
    status = Column(String(20), default="pending")