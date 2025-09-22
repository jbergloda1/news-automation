"""Pydantic schemas for RSS Source model."""

from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime


class RSSSourceBase(BaseModel):
    """Base RSS source schema."""
    name: str
    url: HttpUrl
    description: Optional[str] = None


class RSSSourceCreate(RSSSourceBase):
    """Schema for creating an RSS source."""
    keywords: Optional[List[str]] = None
    exclude_words: Optional[List[str]] = None
    max_articles: int = 5
    enabled: bool = True


class RSSSourceUpdate(BaseModel):
    """Schema for updating an RSS source."""
    name: Optional[str] = None
    url: Optional[HttpUrl] = None
    description: Optional[str] = None
    keywords: Optional[List[str]] = None
    exclude_words: Optional[List[str]] = None
    max_articles: Optional[int] = None
    enabled: Optional[bool] = None


class RSSSourceResponse(RSSSourceBase):
    """Schema for RSS source response."""
    id: int
    enabled: bool
    keywords: Optional[List[str]] = None
    exclude_words: Optional[List[str]] = None
    max_articles: int
    last_fetched: Optional[datetime] = None
    last_success: Optional[datetime] = None
    consecutive_failures: int = 0
    is_active: bool = True
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
