from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_session
from models import WordBook, Word, StudyProgress
from schemas import BookCreate, BookOut, BookWithStats, ImportResponse
from services.deepseek import analyze_word_batch

router = APIRouter(prefix="/api/books", tags=["books"])


@router.get("", response_model=list[BookWithStats])
async def list_books(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(WordBook).order_by(WordBook.created_at.desc()))
    books = result.scalars().all()

    books_with_stats = []
    for book in books:
        total = await session.scalar(select(func.count(Word.id)).where(Word.book_id == book.id))
        studied = await session.scalar(
            select(func.count(StudyProgress.id))
            .join(Word, StudyProgress.word_id == Word.id)
            .where(Word.book_id == book.id)
        )
        known = await session.scalar(
            select(func.count(StudyProgress.id))
            .join(Word, StudyProgress.word_id == Word.id)
            .where(Word.book_id == book.id, StudyProgress.status == "known")
        )
        review = await session.scalar(
            select(func.count(StudyProgress.id))
            .join(Word, StudyProgress.word_id == Word.id)
            .where(Word.book_id == book.id, StudyProgress.status == "review")
        )
        books_with_stats.append(BookWithStats(
            id=book.id, name=book.name, description=book.description,
            created_at=book.created_at,
            total_words=total or 0, studied_words=studied or 0,
            known_words=known or 0, review_words=review or 0,
        ))
    return books_with_stats


@router.post("", response_model=BookOut)
async def create_book(data: BookCreate, session: AsyncSession = Depends(get_session)):
    book = WordBook(name=data.name, description=data.description)
    session.add(book)
    await session.commit()
    await session.refresh(book)
    return book


@router.delete("/{book_id}")
async def delete_book(book_id: int, session: AsyncSession = Depends(get_session)):
    book = await session.get(WordBook, book_id)
    if not book:
        raise HTTPException(404, "Book not found")

    words = await session.execute(select(Word.id).where(Word.book_id == book_id))
    word_ids = [row[0] for row in words]
    if word_ids:
        await session.execute(StudyProgress.__table__.delete().where(StudyProgress.word_id.in_(word_ids)))
    await session.execute(Word.__table__.delete().where(Word.book_id == book_id))
    await session.delete(book)
    await session.commit()
    return {"message": "Deleted"}


@router.post("/{book_id}/import", response_model=ImportResponse)
async def import_words(book_id: int, data: dict, session: AsyncSession = Depends(get_session)):
    book = await session.get(WordBook, book_id)
    if not book:
        raise HTTPException(404, "Book not found")

    words_list = data.get("words", [])
    if not words_list:
        raise HTTPException(400, "Word list cannot be empty")

    imported = 0
    failed = 0
    errors = []

    all_analysis = await analyze_word_batch(words_list)

    for word_text in words_list:
        word_text = word_text.strip().lower()
        if not word_text:
            continue

        analysis = all_analysis.get(word_text, {})
        if analysis:
            word = Word(
                book_id=book_id,
                word=word_text,
                chinese_meaning=analysis.get("chinese_meaning", ""),
                can_breakdown=analysis.get("can_breakdown", 0),
                root_breakdown=analysis.get("root_breakdown", ""),
                etymology=analysis.get("etymology", ""),
                related_words=analysis.get("related_words", ""),
            )
        else:
            word = Word(book_id=book_id, word=word_text)

        session.add(word)
        imported += 1

    await session.commit()
    return ImportResponse(total=len(words_list), imported=imported, failed=failed, errors=errors)
