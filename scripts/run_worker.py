"""Background worker for processing articles."""

import asyncio
import sys
import os
import time
from datetime import datetime

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import AsyncSessionLocal
from app.services.article_service import ArticleService
from app.core.config import settings
import structlog

logger = structlog.get_logger()


async def process_articles_worker():
    """Background worker that processes articles periodically."""
    logger.info("Starting article processing worker")
    
    while True:
        try:
            async with AsyncSessionLocal() as db:
                service = ArticleService(db)
                
                logger.info("Starting article fetch and process cycle")
                articles = await service.fetch_and_process_articles()
                
                logger.info(
                    "Article processing cycle completed",
                    articles_processed=len(articles)
                )
                
        except Exception as e:
            logger.error("Error in article processing worker", error=str(e))
        
        # Wait for next cycle
        logger.info(f"Waiting {settings.rss_update_interval} seconds for next cycle")
        await asyncio.sleep(settings.rss_update_interval)


async def main():
    """Main worker function."""
    logger.info("Starting News Automation Worker", version=settings.version)
    
    # Initialize AI service
    from app.services.ai_service import AIService
    ai_service = AIService()
    await ai_service.initialize()
    
    # Start worker
    await process_articles_worker()


if __name__ == "__main__":
    asyncio.run(main())
