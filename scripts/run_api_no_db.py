"""Run API server without database dependency."""

import sys
import os
from pathlib import Path

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Mock database modules
class MockEngine:
    def begin(self):
        return self
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    async def run_sync(self, func):
        pass

class MockSession:
    def __init__(self):
        pass
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    async def execute(self, query, params=None):
        class MockResult:
            def scalar_one_or_none(self):
                return None
            def scalars(self):
                return []
        return MockResult()
    
    async def commit(self):
        pass
    
    async def rollback(self):
        pass

# Mock the database modules
sys.modules['app.core.database'] = type('MockModule', (), {
    'engine': MockEngine(),
    'AsyncSessionLocal': lambda: MockSession(),
    'Base': type('MockBase', (), {}),
    'get_db': lambda: MockSession()
})()

# Mock the models
sys.modules['app.models'] = type('MockModule', (), {
    'Article': type('MockArticle', (), {}),
    'RSSSource': type('MockRSSSource', (), {}),
    'ProcessingJob': type('MockProcessingJob', (), {})
})()

# Mock the schemas
sys.modules['app.schemas'] = type('MockModule', (), {
    'ArticleResponse': type('MockArticleResponse', (), {}),
    'ArticleList': type('MockArticleList', (), {}),
    'RSSSourceResponse': type('MockRSSSourceResponse', (), {})
})()

# Mock the services
sys.modules['app.services'] = type('MockModule', (), {
    'ArticleService': type('MockArticleService', (), {}),
    'RSSService': type('MockRSSService', (), {}),
    'AIService': type('MockAIService', (), {}),
    'ImageService': type('MockImageService', (), {})
})()

# Create a simple FastAPI app without database
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI(
    title="News Automation API (No Database Mode)",
    version="1.0.0",
    description="News Automation API running without database dependency"
)

@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with API information."""
    return """
    <html>
        <head>
            <title>News Automation API - No Database Mode</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .container { max-width: 800px; margin: 0 auto; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                         color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
                .content { background: #f8f9fa; padding: 20px; border-radius: 10px; }
                .warning { background: #fff3cd; border: 1px solid #ffeaa7; 
                          padding: 15px; border-radius: 5px; margin: 20px 0; }
                .endpoint { background: white; padding: 15px; margin: 10px 0; border-radius: 5px; 
                           border-left: 4px solid #667eea; }
                .method { background: #28a745; color: white; padding: 2px 8px; 
                         border-radius: 3px; font-size: 12px; }
                a { color: #667eea; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📰 News Automation API</h1>
                    <p>Running in No-Database Mode</p>
                </div>
                
                <div class="warning">
                    <h3>⚠️ No Database Mode</h3>
                    <p>This API is running without database connection. Some features may be limited.</p>
                </div>
                
                <div class="content">
                    <h2>🚀 Available Endpoints</h2>
                    
                    <div class="endpoint">
                        <span class="method">GET</span> <strong>/health</strong><br>
                        Health check endpoint
                    </div>
                    
                    <div class="endpoint">
                        <span class="method">GET</span> <strong>/test-rss</strong><br>
                        Test RSS feeds without database
                    </div>
                    
                    <div class="endpoint">
                        <span class="method">GET</span> <strong>/docs</strong><br>
                        API documentation
                    </div>
                    
                    <h3>🔧 Setup Database</h3>
                    <p>To enable full functionality:</p>
                    <ol>
                        <li>Install PostgreSQL</li>
                        <li>Create database 'news_automation'</li>
                        <li>Update .env file with database credentials</li>
                        <li>Run: <code>python scripts/init_db.py</code></li>
                        <li>Restart API server</li>
                    </ol>
                    
                    <h3>🐳 Or Use Docker</h3>
                    <p>Run: <code>docker-compose up -d</code></p>
                </div>
            </div>
        </body>
    </html>
    """

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "mode": "no-database",
        "message": "API is running without database connection"
    }

@app.get("/test-rss")
async def test_rss():
    """Test RSS feeds without database."""
    try:
        import feedparser
        
        # Test BBC RSS feed
        feed = feedparser.parse("http://feeds.bbci.co.uk/news/world/rss.xml")
        
        articles = []
        for entry in feed.entries[:5]:
            articles.append({
                "title": entry.get('title', ''),
                "link": entry.get('link', ''),
                "published": entry.get('published', ''),
                "summary": entry.get('summary', '')[:200] + "..." if len(entry.get('summary', '')) > 200 else entry.get('summary', '')
            })
        
        return {
            "status": "success",
            "source": "BBC World",
            "articles_found": len(articles),
            "articles": articles
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

if __name__ == "__main__":
    print("🚀 Starting News Automation API (No Database Mode)...")
    print("=" * 60)
    print("⚠️  Running without database connection")
    print("📡 Some features may be limited")
    print("🔧 To enable full features, setup database and restart")
    print("=" * 60)
    
    uvicorn.run(
        "scripts.run_api_no_db:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
