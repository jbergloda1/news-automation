"""Article service for managing articles."""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func
from sqlalchemy.orm import selectinload
import structlog
from app.models.article import Article
from app.schemas.article import ArticleCreate, ArticleUpdate
from app.services.rss_service import RSSService
from app.services.ai_service import AIService
from app.services.image_service import ImageService

logger = structlog.get_logger()


class ArticleService:
    """Service for managing articles."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.rss_service = RSSService(db)
        self.ai_service = AIService()
        self.image_service = ImageService()
    
    async def create_article(self, article_data: ArticleCreate) -> Article:
        """Create a new article."""
        try:
            article = Article(**article_data.dict())
            self.db.add(article)
            await self.db.commit()
            await self.db.refresh(article)
            
            logger.info("Article created", article_id=article.id, title=article.title)
            return article
            
        except Exception as e:
            logger.error("Error creating article", error=str(e))
            await self.db.rollback()
            raise
    
    async def get_article(self, article_id: int) -> Optional[Article]:
        """Get article by ID."""
        try:
            result = await self.db.execute(
                select(Article).where(Article.id == article_id)
            )
            return result.scalar_one_or_none()
            
        except Exception as e:
            logger.error("Error getting article", article_id=article_id, error=str(e))
            return None
    
    async def get_articles(self, skip: int = 0, limit: int = 100, 
                          source: Optional[str] = None,
                          status: Optional[str] = None) -> List[Article]:
        """Get articles with pagination and filters."""
        try:
            query = select(Article)
            
            if source:
                query = query.where(Article.source == source)
            
            if status:
                query = query.where(Article.processing_status == status)
            
            query = query.offset(skip).limit(limit).order_by(Article.published_at.desc())
            
            result = await self.db.execute(query)
            return result.scalars().all()
            
        except Exception as e:
            logger.error("Error getting articles", error=str(e))
            return []
    
    async def update_article(self, article_id: int, article_data: ArticleUpdate) -> Optional[Article]:
        """Update an article."""
        try:
            update_data = article_data.dict(exclude_unset=True)
            
            await self.db.execute(
                update(Article)
                .where(Article.id == article_id)
                .values(**update_data)
            )
            await self.db.commit()
            
            return await self.get_article(article_id)
            
        except Exception as e:
            logger.error("Error updating article", article_id=article_id, error=str(e))
            await self.db.rollback()
            return None
    
    async def delete_article(self, article_id: int) -> bool:
        """Delete an article."""
        try:
            await self.db.execute(
                delete(Article).where(Article.id == article_id)
            )
            await self.db.commit()
            
            logger.info("Article deleted", article_id=article_id)
            return True
            
        except Exception as e:
            logger.error("Error deleting article", article_id=article_id, error=str(e))
            await self.db.rollback()
            return False
    
    async def fetch_and_process_articles(self) -> List[Article]:
        """Fetch articles from RSS sources and process them."""
        try:
            logger.info("Starting article fetch and process")
            
            # Fetch articles from RSS sources
            articles_data = await self.rss_service.fetch_all_sources()
            
            processed_articles = []
            
            for article_data in articles_data:
                try:
                    # Check if article already exists
                    existing = await self.db.execute(
                        select(Article).where(Article.link == article_data['link'])
                    )
                    if existing.scalar_one_or_none():
                        continue
                    
                    # Create article
                    article_create = ArticleCreate(**article_data)
                    article = await self.create_article(article_create)
                    
                    # Process with AI
                    ai_result = await self.ai_service.process_article(article_data)
                    await self.update_article(article.id, ArticleUpdate(**ai_result))
                    
                    # Process images
                    image_result = await self.image_service.process_article_images(article_data, article.id)
                    await self.update_article(article.id, ArticleUpdate(**image_result))
                    
                    # Create summary image
                    summary_image = await self.image_service.create_summary_image(
                        {**article_data, **ai_result, **image_result}, 
                        article.id
                    )
                    
                    if summary_image:
                        await self.update_article(article.id, ArticleUpdate(
                            processing_status="completed"
                        ))
                    
                    processed_articles.append(article)
                    
                except Exception as e:
                    logger.error("Error processing individual article", error=str(e))
                    continue
            
            logger.info("Article fetch and process completed", count=len(processed_articles))
            return processed_articles
            
        except Exception as e:
            logger.error("Error in fetch and process articles", error=str(e))
            return []
    
    async def get_article_stats(self) -> Dict[str, Any]:
        """Get article statistics."""
        try:
            # Total articles
            total_result = await self.db.execute(select(func.count(Article.id)))
            total_articles = total_result.scalar()
            
            # Articles by status
            status_result = await self.db.execute(
                select(Article.processing_status, func.count(Article.id))
                .group_by(Article.processing_status)
            )
            status_counts = dict(status_result.fetchall())
            
            # Articles by source
            source_result = await self.db.execute(
                select(Article.source, func.count(Article.id))
                .group_by(Article.source)
            )
            source_counts = dict(source_result.fetchall())
            
            return {
                'total_articles': total_articles,
                'status_counts': status_counts,
                'source_counts': source_counts
            }
            
        except Exception as e:
            logger.error("Error getting article stats", error=str(e))
            return {}
