"""
任务相关的 Pydantic schemas
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskStage(int, Enum):
    """任务阶段枚举"""
    INIT = 0
    BACKGROUND_REMOVAL = 1
    VIRTUAL_TRYON = 2
    VIDEO_GENERATION = 3
    POST_PROCESSING = 4


class TaskResponse(BaseModel):
    """任务响应模型"""
    id: str
    user_id: str
    status: TaskStatus
    current_stage: int
    total_stages: int
    progress_percentage: int
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    """任务列表响应"""
    tasks: list[TaskResponse]
    total: int
    page: int
    page_size: int

