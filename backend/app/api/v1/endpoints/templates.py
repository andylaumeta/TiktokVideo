"""
运镜模板接口
"""
from fastapi import APIRouter, HTTPException
from loguru import logger
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from app.core.database import db

router = APIRouter()


class TemplateResponse(BaseModel):
    """模板响应模型"""
    id: str
    name: str
    display_name: str
    description: Optional[str]
    category: str
    camera_movements: dict
    thumbnail_url: Optional[str]
    preview_video_url: Optional[str]
    applicable_categories: List[str]
    usage_count: int
    average_rating: float
    sort_order: int
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[TemplateResponse])
async def list_templates():
    """
    获取所有可用的运镜模板
    
    返回模板列表，包括预览图、使用次数等信息
    """
    try:
        templates = await db.get_all_templates(active_only=True)
        return [TemplateResponse(**template) for template in templates]
    
    except Exception as e:
        logger.error(f"Failed to list templates: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(template_id: str):
    """
    获取单个模板详情
    """
    try:
        template = await db.get_template_by_id(template_id)
        
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")
        
        return TemplateResponse(**template)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get template: {e}")
        raise HTTPException(status_code=500, detail=str(e))

