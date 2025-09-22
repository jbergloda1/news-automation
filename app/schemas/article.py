"""Pydantic schemas for Article model."""

from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime


class ArticleBase(BaseModel):
    """Base article schema."""
    title: str
    summary: Optional[str] = None
    link: HttpUrl
    source: str
    published_at: datetime


class ArticleCreate(ArticleBase):
    """Schema for creating an article."""
    full_text: Optional[str] = None
    authors: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    country: Optional[str] = None


class ArticleUpdate(BaseModel):
    """Schema for updating an article."""
    title: Optional[str] = None
    summary: Optional[str] = None
    full_text: Optional[str] = None
    summary_en: Optional[str] = None
    summary_vi: Optional[str] = None
    translated: Optional[bool] = None
    summarized: Optional[bool] = None
    top_image_url: Optional[HttpUrl] = None
    top_image_local: Optional[str] = None
    images_urls: Optional[List[str]] = None
    images_local: Optional[List[str]] = None
    authors: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    country: Optional[str] = None
    processing_status: Optional[str] = None
    error_message: Optional[str] = None


class ArticleResponse(ArticleBase):
    """Schema for article response."""
    id: int
    full_text: Optional[str] = None
    summary_en: Optional[str] = None
    summary_vi: Optional[str] = None
    translated: bool = False
    summarized: bool = False
    top_image_url: Optional[str] = None
    top_image_local: Optional[str] = None
    images_urls: Optional[List[str]] = None
    images_local: Optional[List[str]] = None
    authors: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    country: Optional[str] = None
    processing_status: str = "pending"
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ArticleList(BaseModel):
    """Schema for article list response."""
    articles: List[ArticleResponse]
    total: int
    page: int
    size: int
    pages: int
