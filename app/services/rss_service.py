"""RSS service for fetching and processing news feeds."""

import feedparser
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import re
import structlog
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.rss_source import RSSSource
from app.models.article import Article
from app.schemas.article import ArticleCreate
from app.core.config import settings

logger = structlog.get_logger()


class RSSService:
    """Service for handling RSS operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def fetch_articles_from_source(self, source: RSSSource) -> List[Dict[str, Any]]:
        """Fetch articles from a single RSS source."""
        try:
            logger.info("Fetching articles", source=source.name, url=source.url)
            
            # Parse RSS feed
            feed = feedparser.parse(source.url)
            
            if feed.bozo:
                logger.warning("RSS feed parsing warning", source=source.name, error=feed.bozo_exception)
            
            articles = []
            for entry in feed.entries[:source.max_articles]:
                article_data = await self._process_entry(entry, source)
                if article_data:
                    articles.append(article_data)
            
            logger.info("Fetched articles", source=source.name, count=len(articles))
            return articles
            
        except Exception as e:
            logger.error("Error fetching RSS feed", source=source.name, error=str(e))
            return []
    
    async def _process_entry(self, entry: Any, source: RSSSource) -> Optional[Dict[str, Any]]:
        """Process a single RSS entry."""
        try:
            title = entry.get('title', '')
            summary = entry.get('summary', '') or entry.get('description', '')
            link = entry.get('link', '')
            published = entry.get('published', '') or entry.get('updated', '')
            
            # Check if article matches keywords
            if not self._matches_keywords(title, summary, source.keywords or []):
                return None
            
            # Check if article should be excluded
            if self._should_exclude(title, source.exclude_words or []):
                return None
            
            # Parse published date
            published_at = self._parse_published_date(published)
            
            return {
                'title': title,
                'summary': self._clean_html(summary),
                'link': link,
                'source': source.name,
                'published_at': published_at,
                'authors': self._extract_authors(entry),
                'keywords': self._extract_matched_keywords(title, summary, source.keywords or [])
            }
            
        except Exception as e:
            logger.error("Error processing RSS entry", error=str(e))
            return None
    
    def _matches_keywords(self, title: str, summary: str, keywords: List[str]) -> bool:
        """Check if article matches any keywords."""
        if not keywords:
            return True
        
        text_to_check = (title + " " + summary).lower()
        return any(keyword.lower() in text_to_check for keyword in keywords)
    
    def _should_exclude(self, title: str, exclude_words: List[str]) -> bool:
        """Check if article should be excluded."""
        if not exclude_words:
            return False
        
        title_lower = title.lower()
        return any(word.lower() in title_lower for word in exclude_words)
    
    def _parse_published_date(self, published: str) -> datetime:
        """Parse published date string to datetime."""
        try:
            # Try to parse with feedparser's parsed date
            if hasattr(published, 'timetuple'):
                return datetime(*published.timetuple()[:6])
            
            # Fallback to string parsing
            from dateutil import parser
            return parser.parse(published)
        except:
            return datetime.now()
    
    def _clean_html(self, text: str) -> str:
        """Remove HTML tags from text."""
        return re.sub('<[^<]+?>', '', text)
    
    def _extract_authors(self, entry: Any) -> List[str]:
        """Extract authors from RSS entry."""
        authors = []
        if hasattr(entry, 'author'):
            authors.append(entry.author)
        if hasattr(entry, 'authors'):
            authors.extend([author.name for author in entry.authors])
        return authors
    
    def _extract_matched_keywords(self, title: str, summary: str, keywords: List[str]) -> List[str]:
        """Extract which keywords matched the article."""
        text_to_check = (title + " " + summary).lower()
        matched = []
        for keyword in keywords:
            if keyword.lower() in text_to_check:
                matched.append(keyword)
        return matched
    
    async def fetch_all_sources(self) -> List[Dict[str, Any]]:
        """Fetch articles from all enabled RSS sources."""
        # Get all enabled sources
        result = await self.db.execute(
            "SELECT * FROM rss_sources WHERE enabled = true AND is_active = true"
        )
        sources = result.fetchall()
        
        all_articles = []
        for source_data in sources:
            source = RSSSource(**dict(source_data._mapping))
            articles = await self.fetch_articles_from_source(source)
            all_articles.extend(articles)
        
        # Sort by published date (newest first)
        all_articles.sort(key=lambda x: x['published_at'], reverse=True)
        
        # Limit total articles
        return all_articles[:settings.max_total_articles]
    
    async def update_source_status(self, source_id: int, success: bool, error_message: str = None):
        """Update RSS source status after fetching."""
        try:
            if success:
                await self.db.execute(
                    "UPDATE rss_sources SET last_success = NOW(), consecutive_failures = 0 WHERE id = :id",
                    {"id": source_id}
                )
            else:
                await self.db.execute(
                    "UPDATE rss_sources SET consecutive_failures = consecutive_failures + 1 WHERE id = :id",
                    {"id": source_id}
                )
            
            await self.db.execute(
                "UPDATE rss_sources SET last_fetched = NOW() WHERE id = :id",
                {"id": source_id}
            )
            
            await self.db.commit()
            
        except Exception as e:
            logger.error("Error updating source status", source_id=source_id, error=str(e))
            await self.db.rollback()
