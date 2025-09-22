"""Article endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.article_service import ArticleService
from app.schemas.article import ArticleResponse, ArticleList, ArticleCreate, ArticleUpdate

router = APIRouter()


@router.get("/", response_model=ArticleList)
async def get_articles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    source: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get articles with pagination and filters."""
    service = ArticleService(db)
    articles = await service.get_articles(skip=skip, limit=limit, source=source, status=status)
    
    # Get total count for pagination
    total = len(articles)  # In production, you'd want a separate count query
    
    return ArticleList(
        articles=[ArticleResponse.from_orm(article) for article in articles],
        total=total,
        page=skip // limit + 1,
        size=limit,
        pages=(total + limit - 1) // limit
    )


@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(
    article_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get article by ID."""
    service = ArticleService(db)
    article = await service.get_article(article_id)
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    return ArticleResponse.from_orm(article)


@router.post("/", response_model=ArticleResponse)
async def create_article(
    article_data: ArticleCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new article."""
    service = ArticleService(db)
    article = await service.create_article(article_data)
    return ArticleResponse.from_orm(article)


@router.put("/{article_id}", response_model=ArticleResponse)
async def update_article(
    article_id: int,
    article_data: ArticleUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an article."""
    service = ArticleService(db)
    article = await service.update_article(article_id, article_data)
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    return ArticleResponse.from_orm(article)


@router.delete("/{article_id}")
async def delete_article(
    article_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete an article."""
    service = ArticleService(db)
    success = await service.delete_article(article_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Article not found")
    
    return {"message": "Article deleted successfully"}


@router.post("/fetch")
async def fetch_articles(
    db: AsyncSession = Depends(get_db)
):
    """Fetch and process articles from RSS sources."""
    service = ArticleService(db)
    articles = await service.fetch_and_process_articles()
    
    return {
        "message": f"Successfully processed {len(articles)} articles",
        "articles": [ArticleResponse.from_orm(article) for article in articles]
    }


@router.get("/stats/summary")
async def get_article_stats(
    db: AsyncSession = Depends(get_db)
):
    """Get article statistics."""
    service = ArticleService(db)
    stats = await service.get_article_stats()
    return stats
