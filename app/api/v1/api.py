"""API v1 router configuration."""

from fastapi import APIRouter
from app.api.v1.endpoints import articles, rss_sources

api_router = APIRouter()

api_router.include_router(articles.router, prefix="/articles", tags=["articles"])
api_router.include_router(rss_sources.router, prefix="/rss-sources", tags=["rss-sources"])
