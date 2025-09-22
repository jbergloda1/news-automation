"""Pydantic schemas for Processing Job model."""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class ProcessingJobCreate(BaseModel):
    """Schema for creating a processing job."""
    job_type: str
    article_id: Optional[int] = None
    parameters: Optional[Dict[str, Any]] = None


class ProcessingJobResponse(BaseModel):
    """Schema for processing job response."""
    id: int
    job_type: str
    status: str
    article_id: Optional[int] = None
    parameters: Optional[Dict[str, Any]] = None
    progress: int = 0
    current_step: Optional[str] = None
    total_steps: int = 1
    result_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
