from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from database import get_session
from models import Word, DifficultWord

router = APIRouter(prefix="/api/difficult", tags=["difficult"])


@router.get("")
async def list_difficult(status: str = Query(None), session: AsyncSession = Depends(get_session)):
    q = select(DifficultWord, Word).join(Word, DifficultWord.word_id == Word.id)
    if status:
        q = q.where(DifficultWord.status == status)
    q = q.order_by(DifficultWord.added_at.desc())
    result = await session.execute(q)
    rows = result.all()
    return [{"word_id": d.word_id, "word": w.word, "chinese_meaning": w.chinese_meaning, "status": d.status, "book_id": w.book_id} for d, w in rows]


@router.post("/{word_id}")
async def add_difficult(word_id: int, session: AsyncSession = Depends(get_session)):
    word = await session.get(Word, word_id)
    if not word:
        raise HTTPException(404, "Word not found")
    existing = await session.execute(select(DifficultWord).where(DifficultWord.word_id == word_id))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Word already in difficult list")
    d = DifficultWord(word_id=word_id, added_at=datetime.now(), status="pending")
    session.add(d)
    await session.commit()
    return {"message": "Added to difficult list"}


@router.delete("/{word_id}")
async def remove_difficult(word_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(DifficultWord).where(DifficultWord.word_id == word_id))
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Word not in difficult list")
    await session.delete(d)
    await session.commit()
    return {"message": "Removed"}


@router.post("/{word_id}/learned")
async def mark_learned(word_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(DifficultWord).where(DifficultWord.word_id == word_id))
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Not in difficult list")
    d.status = "learned"
    await session.commit()
    return {"message": "Marked as learned"}


@router.get("/study")
async def get_difficult_word(session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(DifficultWord, Word)
        .join(Word, DifficultWord.word_id == Word.id)
        .where(DifficultWord.status == "pending")
        .order_by(DifficultWord.added_at)
        .limit(1)
    )
    row = result.one_or_none()
    if not row:
        raise HTTPException(404, "No pending difficult words")
    d, w = row
    return {"word_id": w.id, "word": w.word, "chinese_meaning": w.chinese_meaning}