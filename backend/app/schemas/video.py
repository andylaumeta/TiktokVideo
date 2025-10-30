"""
视频相关的 Pydantic schemas
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class VideoResponse(BaseModel):
    """视频响应模型"""
    id: str
    task_id: str
    user_id: str
    template_id: str
    original_image_url: str
    extracted_image_url: Optional[str] = None
    tryon_images_urls: Optional[List[str]] = None
    generated_video_url: Optional[str] = None
    final_video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    metadata: Optional[dict] = None
    view_count: int
    download_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class VideoListResponse(BaseModel):
    """视频列表响应"""
    videos: List[VideoResponse]
    total: int
    page: int
    page_size: int

