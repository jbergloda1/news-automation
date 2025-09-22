"""Pydantic schemas for API request/response models."""

from .article import ArticleCreate, ArticleUpdate, ArticleResponse, ArticleList
from .rss_source import RSSSourceCreate, RSSSourceUpdate, RSSSourceResponse
from .processing_job import ProcessingJobResponse, ProcessingJobCreate

__all__ = [
    "ArticleCreate", "ArticleUpdate", "ArticleResponse", "ArticleList",
    "RSSSourceCreate", "RSSSourceUpdate", "RSSSourceResponse",
    "ProcessingJobResponse", "ProcessingJobCreate"
]
