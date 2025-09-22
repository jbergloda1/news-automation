"""Main FastAPI application."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import structlog
from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1.api import api_router

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Create FastAPI app
app = FastAPI(
    title=settings.project_name,
    version=settings.version,
    description="Automated news aggregation, summarization, and content generation API",
    openapi_url=f"{settings.api_v1_str}/openapi.json",
    docs_url=f"{settings.api_v1_str}/docs",
    redoc_url=f"{settings.api_v1_str}/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix=settings.api_v1_str)


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    logger.info("Starting News Automation API", version=settings.version)
    
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("Database tables created successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    logger.info("Shutting down News Automation API")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with API information."""
    return """
    <html>
        <head>
            <title>News Automation API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .container { max-width: 800px; margin: 0 auto; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                         color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
                .content { background: #f8f9fa; padding: 20px; border-radius: 10px; }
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
                    <p>Automated news aggregation, summarization, and content generation</p>
                    <p><strong>Version:</strong> {version}</p>
                </div>
                
                <div class="content">
                    <h2>🚀 Quick Start</h2>
                    <p>This API provides automated news processing with AI-powered summarization and translation.</p>
                    
                    <h3>📋 Available Endpoints</h3>
                    
                    <div class="endpoint">
                        <span class="method">GET</span> <strong>/api/v1/articles/</strong><br>
                        Get all articles with pagination and filters
                    </div>
                    
                    <div class="endpoint">
                        <span class="method">POST</span> <strong>/api/v1/articles/fetch</strong><br>
                        Fetch and process articles from RSS sources
                    </div>
                    
                    <div class="endpoint">
                        <span class="method">GET</span> <strong>/api/v1/articles/stats/summary</strong><br>
                        Get article statistics and metrics
                    </div>
                    
                    <div class="endpoint">
                        <span class="method">GET</span> <strong>/api/v1/rss-sources/</strong><br>
                        Manage RSS news sources
                    </div>
                    
                    <h3>📚 Documentation</h3>
                    <p>
                        <a href="/api/v1/docs">📖 Interactive API Documentation (Swagger)</a><br>
                        <a href="/api/v1/redoc">📋 Alternative Documentation (ReDoc)</a>
                    </p>
                    
                    <h3>🔧 Features</h3>
                    <ul>
                        <li>RSS feed aggregation from multiple sources</li>
                        <li>AI-powered article summarization</li>
                        <li>Automatic translation (English → Vietnamese)</li>
                        <li>Image processing and TikTok-ready content generation</li>
                        <li>RESTful API with comprehensive documentation</li>
                    </ul>
                </div>
            </div>
        </body>
    </html>
    """.format(version=settings.version)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.version,
        "service": "news-automation-api"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
