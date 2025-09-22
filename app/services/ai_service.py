"""AI service for summarization and translation."""

import asyncio
from typing import Optional, Dict, Any
import structlog
from transformers import pipeline
from app.core.config import settings

logger = structlog.get_logger()


class AIService:
    """Service for AI operations like summarization and translation."""
    
    def __init__(self):
        self.summarizer = None
        self.translator = None
        self._initialized = False
    
    async def initialize(self):
        """Initialize AI models."""
        if self._initialized:
            return
        
        try:
            logger.info("Initializing AI models")
            
            # Initialize summarizer
            self.summarizer = pipeline(
                "summarization",
                model=settings.summarization_model,
                device=-1  # CPU
            )
            
            # Initialize translator
            self.translator = pipeline(
                "translation",
                model=settings.translation_model,
                src_lang="en_XX",
                tgt_lang="vi_VN",
                device=-1  # CPU
            )
            
            self._initialized = True
            logger.info("AI models initialized successfully")
            
        except Exception as e:
            logger.error("Error initializing AI models", error=str(e))
            raise
    
    async def summarize_text(self, text: str, max_length: int = 80, min_length: int = 40) -> Optional[str]:
        """Summarize text using AI model."""
        if not self._initialized:
            await self.initialize()
        
        if not text or len(text.split()) < 60:
            return None
        
        try:
            logger.info("Summarizing text", text_length=len(text))
            
            # Run summarization in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self.summarizer(
                    text,
                    max_length=max_length,
                    min_length=min_length,
                    do_sample=False
                )
            )
            
            summary = result[0]['summary_text']
            logger.info("Text summarized successfully", summary_length=len(summary))
            return summary
            
        except Exception as e:
            logger.error("Error summarizing text", error=str(e))
            return None
    
    async def translate_text(self, text: str, max_length: int = 120, min_length: int = 30) -> Optional[str]:
        """Translate text from English to Vietnamese."""
        if not self._initialized:
            await self.initialize()
        
        if not text:
            return None
        
        try:
            logger.info("Translating text", text_length=len(text))
            
            # Run translation in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self.translator(
                    text,
                    max_length=max_length,
                    min_length=min_length,
                    num_beams=4,
                    do_sample=False
                )
            )
            
            translation = result[0]['translation_text']
            logger.info("Text translated successfully", translation_length=len(translation))
            return translation
            
        except Exception as e:
            logger.error("Error translating text", error=str(e))
            return None
    
    async def process_article(self, article_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process article with summarization and translation."""
        if not self._initialized:
            await self.initialize()
        
        try:
            # Get text to process
            text_to_process = article_data.get('full_text', '') or article_data.get('summary', '')
            
            if not text_to_process:
                return {
                    'summary_en': None,
                    'summary_vi': None,
                    'summarized': False,
                    'translated': False
                }
            
            # Summarize
            summary_en = await self.summarize_text(text_to_process)
            
            # Translate summary
            summary_vi = None
            if summary_en:
                summary_vi = await self.translate_text(summary_en)
            
            # Add country prefix to Vietnamese summary
            if summary_vi and article_data.get('country'):
                summary_vi = f"{article_data['country']}: {summary_vi}"
            
            return {
                'summary_en': summary_en,
                'summary_vi': summary_vi,
                'summarized': summary_en is not None,
                'translated': summary_vi is not None
            }
            
        except Exception as e:
            logger.error("Error processing article", error=str(e))
            return {
                'summary_en': None,
                'summary_vi': None,
                'summarized': False,
                'translated': False
            }
    
    def extract_country(self, title: str) -> str:
        """Extract country from article title."""
        import re
        
        if not title:
            return ""
        
        # Look for country pattern at the beginning of title
        match = re.match(r"^([\wÀ-Ỵà-ỵ\s\-]+?)(:|\-)", title)
        if match:
            return match.group(1).strip()
        
        return ""
