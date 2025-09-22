"""Image service for processing and generating images."""

import os
import asyncio
import hashlib
from typing import Optional, List, Dict, Any
from urllib.parse import urlparse
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import textwrap
import structlog
from app.core.config import settings

logger = structlog.get_logger()


class ImageService:
    """Service for image processing operations."""
    
    def __init__(self):
        self.upload_dir = settings.upload_dir
        self.output_dir = settings.output_dir
        self.temp_dir = settings.temp_dir
        
        # Create directories
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
    
    async def download_image(self, url: str, folder: str, prefix: str = "img") -> Optional[str]:
        """Download image from URL to local storage."""
        try:
            logger.info("Downloading image", url=url)
            
            # Run download in thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: requests.get(url, timeout=10)
            )
            
            if response.status_code == 200:
                # Generate filename
                ext = os.path.splitext(urlparse(url).path)[-1]
                if not ext or len(ext) > 5:
                    ext = ".jpg"
                
                filename = f"{prefix}_{hashlib.md5(url.encode()).hexdigest()}{ext}"
                filepath = os.path.join(folder, filename)
                
                # Save image
                with open(filepath, "wb") as f:
                    f.write(response.content)
                
                logger.info("Image downloaded successfully", filepath=filepath)
                return filepath
            
        except Exception as e:
            logger.error("Error downloading image", url=url, error=str(e))
        
        return None
    
    async def process_article_images(self, article_data: Dict[str, Any], article_id: int) -> Dict[str, Any]:
        """Process all images for an article."""
        try:
            # Create article folder
            article_folder = os.path.join(self.output_dir, f"article_{article_id}")
            os.makedirs(article_folder, exist_ok=True)
            
            result = {
                'top_image_local': None,
                'images_local': []
            }
            
            # Download top image
            top_image_url = article_data.get('top_image_url')
            if top_image_url:
                top_image_local = await self.download_image(
                    top_image_url, article_folder, "top"
                )
                result['top_image_local'] = top_image_local
            
            # Download all images
            images_urls = article_data.get('images_urls', [])
            for i, img_url in enumerate(images_urls):
                img_local = await self.download_image(
                    img_url, article_folder, f"img{i+1}"
                )
                if img_local:
                    result['images_local'].append(img_local)
            
            return result
            
        except Exception as e:
            logger.error("Error processing article images", article_id=article_id, error=str(e))
            return {'top_image_local': None, 'images_local': []}
    
    async def create_tiktok_image(self, image_path: str, summary: str, 
                                target_w: int = None, target_h: int = None) -> Optional[str]:
        """Create TikTok-ready image with text overlay."""
        if not os.path.exists(image_path):
            return None
        
        target_w = target_w or settings.tiktok_width
        target_h = target_h or settings.tiktok_height
        
        try:
            logger.info("Creating TikTok image", image_path=image_path)
            
            # Run image processing in thread pool
            loop = asyncio.get_event_loop()
            result_path = await loop.run_in_executor(
                None,
                self._create_tiktok_image_sync,
                image_path, summary, target_w, target_h
            )
            
            logger.info("TikTok image created successfully", result_path=result_path)
            return result_path
            
        except Exception as e:
            logger.error("Error creating TikTok image", error=str(e))
            return None
    
    def _create_tiktok_image_sync(self, image_path: str, summary: str, 
                                target_w: int, target_h: int) -> str:
        """Synchronous TikTok image creation."""
        # Load original image
        img = Image.open(image_path).convert("RGB")
        orig_w, orig_h = img.size
        
        # Create background (blurred and scaled)
        scale = max(target_w / orig_w, target_h / orig_h)
        bg_w, bg_h = int(orig_w * scale), int(orig_h * scale)
        bg = img.resize((bg_w, bg_h), Image.LANCZOS)
        
        # Crop to target size
        left = (bg_w - target_w) // 2
        top = (bg_h - target_h) // 2
        bg_cropped = bg.crop((left, top, left + target_w, top + target_h))
        bg_blurred = bg_cropped.filter(ImageFilter.GaussianBlur(radius=settings.blur_radius))
        
        # Create foreground (original image, fitted)
        max_fg_w = int(target_w * 0.92)
        max_fg_h = int(target_h * 0.60)
        fg = img.copy()
        fg.thumbnail((max_fg_w, max_fg_h), Image.LANCZOS)
        fg_w, fg_h = fg.size
        fg_x = (target_w - fg_w) // 2
        fg_y = (target_h - fg_h) // 2 - int(target_h * 0.03)
        
        # Combine background and foreground
        base = bg_blurred.convert("RGBA")
        base.paste(fg.convert("RGBA"), (fg_x, fg_y), fg.convert("RGBA"))
        
        # Add text overlay
        final_img = self._add_text_overlay(base, summary, target_w, target_h)
        
        # Save result
        output_path = os.path.join(self.output_dir, f"tiktok_{hashlib.md5(summary.encode()).hexdigest()}.jpg")
        final_img.convert("RGB").save(output_path, quality=settings.image_quality)
        
        return output_path
    
    def _add_text_overlay(self, img: Image.Image, text: str, target_w: int, target_h: int) -> Image.Image:
        """Add text overlay to image."""
        # Create text layer
        txt_layer = Image.new("RGBA", (target_w, target_h), (255, 255, 255, 0))
        draw = ImageDraw.Draw(txt_layer)
        
        # Load font
        try:
            font_size = int(target_h * 0.055)
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
        except:
            font = ImageFont.load_default()
        
        # Wrap text
        max_chars = max(20, int((target_w * 0.9) / max(8, font_size * 0.6)))
        wrapped_text = textwrap.fill(text, width=max_chars)
        
        # Calculate text position
        bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=font)
        text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x = (target_w - text_w) // 2
        y = (target_h - text_h) // 2
        
        # Draw background rectangle
        margin_x, margin_y = int(font_size * 0.8), int(font_size * 0.8)
        rect_x0, rect_y0 = max(0, x - margin_x), max(0, y - margin_y)
        rect_x1, rect_y1 = min(target_w, x + text_w + margin_x), min(target_h, y + text_h + margin_y)
        
        draw.rectangle((rect_x0, rect_y0, rect_x1, rect_y1), fill=(0, 0, 0, 160))
        
        # Draw text
        draw.multiline_text((x, y), wrapped_text, font=font, fill=(255, 255, 255, 255), align="center")
        
        # Combine layers
        return Image.alpha_composite(img, txt_layer)
    
    async def create_summary_image(self, article_data: Dict[str, Any], article_id: int) -> Optional[str]:
        """Create image with article summary."""
        top_image_local = article_data.get('top_image_local')
        summary_vi = article_data.get('summary_vi')
        
        if not top_image_local or not summary_vi:
            return None
        
        return await self.create_tiktok_image(top_image_local, summary_vi)
