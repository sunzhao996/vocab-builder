from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from database import get_session
from models import Word, WordBook, StudyProgress, DifficultWord
from schemas import ProgressUpdate, ReviewWordOut, StatsOut

router = APIRouter(prefix="/api/progress", tags=["study"])


@router.post("/{word_id}")
async def update_progress(word_id: int, data: ProgressUpdate, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(StudyProgress).where(StudyProgress.word_id == word_id)
    )
    progress = result.scalar_one_or_none()

    if progress:
        progress.status = data.status
        if data.status == "review":
            progress.wrong_count = (progress.wrong_count or 0) + 1
        progress.last_studied_at = datetime.now()
    else:
        wrong = 1 if data.status == "review" else 0
        progress = StudyProgress(
            word_id=word_id,
            status=data.status,
            wrong_count=wrong,
            last_studied_at=datetime.now(),
        )
        session.add(progress)

    await session.commit()
    return {"message": "OK"}


@router.get("/review", response_model=list[ReviewWordOut])
async def get_review_words(session: AsyncSession = Depends(get_session)):
    """Words that need a second review (clicked '我会了' first time)"""
    result = await session.execute(
        select(Word, StudyProgress, WordBook.name)
        .join(StudyProgress, Word.id == StudyProgress.word_id)
        .join(WordBook, Word.book_id == WordBook.id)
        .where(StudyProgress.status == "review")
        .order_by(WordBook.name, StudyProgress.last_studied_at)
    )
    rows = result.all()
    return [
        ReviewWordOut(
            word_id=word.id,
            word=word.word,
            status=progress.status,
            wrong_count=progress.wrong_count,
            last_studied_at=progress.last_studied_at,
            chinese_meaning=word.chinese_meaning,
            book_id=word.book_id,
        )
        for word, progress, book_name in rows
    ]


@router.get("/daily")
async def get_daily_progress(session: AsyncSession = Depends(get_session)):
    today = datetime.now().date()
    result = await session.execute(
        select(func.count(StudyProgress.id))
        .where(func.date(StudyProgress.last_studied_at) == today, StudyProgress.status == "review")
    )
    studied_today = result.scalar() or 0
    return {"studied_today": studied_today}


@router.delete("/{word_id}")
async def reset_progress_ep(word_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(StudyProgress).where(StudyProgress.word_id == word_id)
    )
    progress = result.scalar_one_or_none()
    if progress:
        await session.delete(progress)
        await session.commit()
    return {"message": "Reset"}


@router.get("/stats/{book_id}", response_model=StatsOut)
async def get_stats(book_id: int, session: AsyncSession = Depends(get_session)):
    total = await session.scalar(select(func.count(Word.id)).where(Word.book_id == book_id))
    new_count = total - await session.scalar(
        select(func.count(StudyProgress.id))
        .join(Word, StudyProgress.word_id == Word.id)
        .where(Word.book_id == book_id)
    )
    known = await session.scalar(
        select(func.count(StudyProgress.id))
        .join(Word, StudyProgress.word_id == Word.id)
        .where(Word.book_id == book_id, StudyProgress.status == "known")
    )
    review = await session.scalar(
        select(func.count(StudyProgress.id))
        .join(Word, StudyProgress.word_id == Word.id)
        .where(Word.book_id == book_id, StudyProgress.status == "review")
    )
    difficult = await session.scalar(
        select(func.count(DifficultWord.id))
        .join(Word, DifficultWord.word_id == Word.id)
        .where(Word.book_id == book_id)
    )

    total_words = total or 0
    completed_pct = (known or 0) / total_words * 100 if total_words > 0 else 0

    return StatsOut(
        total_words=total_words,
        new_words=(new_count or 0),
        learning_words=(difficult or 0),
        known_words=(known or 0),
        review_words=(review or 0),
        completed_percent=round(completed_pct, 1),
    )