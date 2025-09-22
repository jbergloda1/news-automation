"""RSS Sources endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.rss_source import RSSSource
from app.schemas.rss_source import RSSSourceResponse, RSSSourceCreate, RSSSourceUpdate

router = APIRouter()


@router.get("/", response_model=List[RSSSourceResponse])
async def get_rss_sources(
    db: AsyncSession = Depends(get_db)
):
    """Get all RSS sources."""
    result = await db.execute(select(RSSSource))
    sources = result.scalars().all()
    return [RSSSourceResponse.from_orm(source) for source in sources]


@router.get("/{source_id}", response_model=RSSSourceResponse)
async def get_rss_source(
    source_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get RSS source by ID."""
    result = await db.execute(select(RSSSource).where(RSSSource.id == source_id))
    source = result.scalar_one_or_none()
    
    if not source:
        raise HTTPException(status_code=404, detail="RSS source not found")
    
    return RSSSourceResponse.from_orm(source)


@router.post("/", response_model=RSSSourceResponse)
async def create_rss_source(
    source_data: RSSSourceCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new RSS source."""
    source = RSSSource(**source_data.dict())
    db.add(source)
    await db.commit()
    await db.refresh(source)
    
    return RSSSourceResponse.from_orm(source)


@router.put("/{source_id}", response_model=RSSSourceResponse)
async def update_rss_source(
    source_id: int,
    source_data: RSSSourceUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an RSS source."""
    update_data = source_data.dict(exclude_unset=True)
    
    await db.execute(
        f"UPDATE rss_sources SET {', '.join([f'{k} = :{k}' for k in update_data.keys()])} WHERE id = :id",
        {**update_data, "id": source_id}
    )
    await db.commit()
    
    # Get updated source
    result = await db.execute(select(RSSSource).where(RSSSource.id == source_id))
    source = result.scalar_one_or_none()
    
    if not source:
        raise HTTPException(status_code=404, detail="RSS source not found")
    
    return RSSSourceResponse.from_orm(source)


@router.delete("/{source_id}")
async def delete_rss_source(
    source_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete an RSS source."""
    await db.execute(f"DELETE FROM rss_sources WHERE id = :id", {"id": source_id})
    await db.commit()
    
    return {"message": "RSS source deleted successfully"}


@router.post("/{source_id}/test")
async def test_rss_source(
    source_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Test RSS source connection."""
    result = await db.execute(select(RSSSource).where(RSSSource.id == source_id))
    source = result.scalar_one_or_none()
    
    if not source:
        raise HTTPException(status_code=404, detail="RSS source not found")
    
    # Test RSS feed
    from app.services.rss_service import RSSService
    service = RSSService(db)
    articles = await service.fetch_articles_from_source(source)
    
    return {
        "message": f"RSS source test completed",
        "articles_found": len(articles),
        "status": "success" if articles else "failed"
    }
