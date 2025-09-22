"""Initialize database with default data."""

import asyncio
import sys
import os
import json
from pathlib import Path

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from app.core.database import AsyncSessionLocal, engine, Base
    from app.models.rss_source import RSSSource
    from app.core.config import settings
    DATABASE_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import database modules: {e}")
    DATABASE_AVAILABLE = False


async def init_database():
    """Initialize database with default data."""
    if not DATABASE_AVAILABLE:
        print("Database modules not available. Creating fallback configuration...")
        create_fallback_config()
        return
    
    try:
        # Test database connection first
        print("Testing database connection...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✅ Database connection successful!")
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        print("Creating fallback configuration...")
        create_fallback_config()
        return
    
    # Create default RSS sources
    default_sources = [
        {
            "name": "BBC World",
            "url": "http://feeds.bbci.co.uk/news/world/rss.xml",
            "description": "BBC World News RSS Feed",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"],
            "exclude_words": ["key events", "roundup", "top stories", "live updates"],
            "max_articles": 5,
            "enabled": True
        },
        {
            "name": "Reuters World",
            "url": "https://www.reuters.com/world/rss",
            "description": "Reuters World News RSS Feed",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"],
            "exclude_words": ["key events", "roundup", "top stories", "live updates"],
            "max_articles": 5,
            "enabled": True
        },
        {
            "name": "Al Jazeera",
            "url": "https://www.aljazeera.com/xml/rss/all.xml",
            "description": "Al Jazeera News RSS Feed",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"],
            "exclude_words": ["key events", "roundup", "top stories", "live updates"],
            "max_articles": 5,
            "enabled": True
        },
        {
            "name": "AP News",
            "url": "https://apnews.com/hub/world-news?outputType=rss",
            "description": "Associated Press World News RSS Feed",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"],
            "exclude_words": ["key events", "roundup", "top stories", "live updates"],
            "max_articles": 5,
            "enabled": True
        }
    ]
    
    try:
        async with AsyncSessionLocal() as db:
            for source_data in default_sources:
                # Check if source already exists
                from sqlalchemy import select
                existing = await db.execute(
                    select(RSSSource).where(RSSSource.name == source_data["name"])
                )
                if existing.scalar_one_or_none():
                    print(f"Source {source_data['name']} already exists, skipping...")
                    continue
                
                # Create new source
                source = RSSSource(**source_data)
                db.add(source)
                print(f"Created RSS source: {source_data['name']}")
            
            await db.commit()
            print("✅ Database initialization completed successfully!")
            
    except Exception as e:
        print(f"❌ Error during database initialization: {e}")
        print("Creating fallback configuration...")
        create_fallback_config()


def create_fallback_config():
    """Create fallback configuration files when database is not available."""
    print("Creating fallback configuration files...")
    
    # Create config directory
    config_dir = Path("config")
    config_dir.mkdir(exist_ok=True)
    
    # Default RSS sources configuration
    default_sources = [
        {
            "name": "BBC World",
            "url": "http://feeds.bbci.co.uk/news/world/rss.xml",
            "description": "BBC World News RSS Feed",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"],
            "exclude_words": ["key events", "roundup", "top stories", "live updates"],
            "max_articles": 5,
            "enabled": True
        },
        {
            "name": "Reuters World",
            "url": "https://www.reuters.com/world/rss",
            "description": "Reuters World News RSS Feed",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"],
            "exclude_words": ["key events", "roundup", "top stories", "live updates"],
            "max_articles": 5,
            "enabled": True
        },
        {
            "name": "Al Jazeera",
            "url": "https://www.aljazeera.com/xml/rss/all.xml",
            "description": "Al Jazeera News RSS Feed",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"],
            "exclude_words": ["key events", "roundup", "top stories", "live updates"],
            "max_articles": 5,
            "enabled": True
        },
        {
            "name": "AP News",
            "url": "https://apnews.com/hub/world-news?outputType=rss",
            "description": "Associated Press World News RSS Feed",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"],
            "exclude_words": ["key events", "roundup", "top stories", "live updates"],
            "max_articles": 5,
            "enabled": True
        }
    ]
    
    # Save RSS sources configuration
    rss_config_path = config_dir / "rss_sources.json"
    with open(rss_config_path, "w", encoding="utf-8") as f:
        json.dump(default_sources, f, indent=2, ensure_ascii=False)
    
    print(f"✅ RSS sources configuration saved to: {rss_config_path}")
    
    # Create .env file if it doesn't exist
    env_path = Path(".env")
    if not env_path.exists():
        env_example_path = Path("env.example")
        if env_example_path.exists():
            import shutil
            shutil.copy(env_example_path, env_path)
            print(f"✅ Environment file created from template: {env_path}")
        else:
            # Create basic .env file
            env_content = """# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/news_automation
DATABASE_URL_ASYNC=postgresql+asyncpg://username:password@localhost:5432/news_automation

# API Configuration
API_V1_STR=/api/v1
PROJECT_NAME=News Automation API
VERSION=1.0.0
DEBUG=True

# RSS Configuration
RSS_UPDATE_INTERVAL=1800
MAX_ARTICLES_PER_SOURCE=5
MAX_TOTAL_ARTICLES=20

# AI Configuration
SUMMARIZATION_MODEL=facebook/bart-large-cnn
TRANSLATION_MODEL=facebook/mbart-large-50-many-to-many-mmt

# Image Processing
TIKTOK_WIDTH=1080
TIKTOK_HEIGHT=1920
IMAGE_QUALITY=95
BLUR_RADIUS=6

# Storage
UPLOAD_DIR=./uploads
OUTPUT_DIR=./outputs
TEMP_DIR=./temp

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
"""
            with open(env_path, "w", encoding="utf-8") as f:
                f.write(env_content)
            print(f"✅ Basic environment file created: {env_path}")
    
    print("✅ Fallback configuration completed!")
    print("\n📝 Next steps:")
    print("1. Install PostgreSQL and create database 'news_automation'")
    print("2. Update .env file with your database credentials")
    print("3. Run 'python scripts/init_db.py' again")
    print("4. Or use Docker: 'docker-compose up -d'")


def check_database_connection():
    """Check if database is available and accessible."""
    if not DATABASE_AVAILABLE:
        return False
    
    try:
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        async def test_connection():
            async with engine.begin() as conn:
                await conn.execute("SELECT 1")
            return True
        
        result = loop.run_until_complete(test_connection())
        loop.close()
        return result
    except Exception:
        return False


if __name__ == "__main__":
    print("🚀 Initializing News Automation Database...")
    print("=" * 50)
    
    if check_database_connection():
        print("✅ Database connection available")
        asyncio.run(init_database())
    else:
        print("❌ Database connection not available")
        create_fallback_config()
    
    print("=" * 50)
    print("✅ Initialization completed!")
