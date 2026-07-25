from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_session
from models import Word, StudyProgress
from schemas import WordOut, WordStudyOut

router = APIRouter(prefix="/api/books/{book_id}/words", tags=["words"])


@router.get("", response_model=list[WordOut])
async def list_words(book_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Word).where(Word.book_id == book_id).order_by(Word.id))
    return result.scalars().all()


@router.get("/study", response_model=WordStudyOut)
async def get_study_word(
    book_id: int,
    mode: str = Query("normal"),
    offset: int = Query(0),
    session: AsyncSession = Depends(get_session),
):
    if mode == "review":
        result = await session.execute(
            select(Word)
            .join(StudyProgress, Word.id == StudyProgress.word_id)
            .where(Word.book_id == book_id, StudyProgress.status.in_(["learning", "review"]))
            .order_by(Word.id)
            .offset(offset)
            .limit(1)
        )
    elif mode == "difficult":
        from models import DifficultWord
        result = await session.execute(
            select(Word)
            .join(DifficultWord, Word.id == DifficultWord.word_id)
            .order_by(DifficultWord.added_at)
            .offset(offset)
            .limit(1)
        )
    else:
        # Normal and random modes: skip already studied words
        from models import StudyProgress
        studied_sub = select(StudyProgress.word_id)
        
        if mode == "random":
            count = await session.scalar(
                select(func.count(Word.id)).where(Word.book_id == book_id, ~Word.id.in_(studied_sub))
            )
            if not count:
                raise HTTPException(404, "No more words")
            import random
            rand_offset = random.randint(0, count - 1)
            result = await session.execute(
                select(Word).where(Word.book_id == book_id, ~Word.id.in_(studied_sub)).order_by(Word.id).offset(rand_offset).limit(1)
            )
        else:
            result = await session.execute(
                select(Word).where(Word.book_id == book_id, ~Word.id.in_(studied_sub)).order_by(Word.id).offset(offset).limit(1)
            )

    word = result.scalar_one_or_none()
    if not word:
        raise HTTPException(404, "No more words")

    return WordStudyOut(id=word.id, word=word.word, chinese_meaning=word.chinese_meaning or "")


# Word detail - also accessible standalone
word_detail_router = APIRouter(prefix="/api/words", tags=["words"])


@word_detail_router.get("/{word_id}", response_model=WordOut)
async def get_word_detail(word_id: int, session: AsyncSession = Depends(get_session)):
    word = await session.get(Word, word_id)
    if not word:
        raise HTTPException(404, "Word not found")
    return word
