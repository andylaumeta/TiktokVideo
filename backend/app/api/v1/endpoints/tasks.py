"""
任务查询接口
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from loguru import logger
from typing import Optional

from app.core.database import db
from app.schemas.task import TaskResponse, TaskListResponse
from app.tasks.pipeline import cancel_task_pipeline
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task_status(
    task_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    查询任务状态
    
    返回任务的当前状态、进度百分比、当前阶段等信息
    """
    try:
        task = await db.get_task_by_id(task_id)
        
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        # 验证权限
        if task['user_id'] != current_user['id']:
            raise HTTPException(status_code=403, detail="Access denied")
        
        return TaskResponse(**task)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get task status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=TaskListResponse)
async def list_user_tasks(
    status: Optional[str] = Query(None, description="按状态筛选"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: dict = Depends(get_current_user)
):
    """
    获取当前用户的任务列表
    
    - **status**: 可选，筛选特定状态的任务
    - **page**: 页码（从1开始）
    - **page_size**: 每页数量（最大100）
    """
    try:
        user_id = current_user['id']
        offset = (page - 1) * page_size
        
        tasks = await db.get_user_tasks(
            user_id=user_id,
            status=status,
            limit=page_size,
            offset=offset
        )
        
        # 获取总数（简化处理，实际可能需要单独的count查询）
        total = len(tasks)
        
        task_responses = [TaskResponse(**task) for task in tasks]
        
        return TaskListResponse(
            tasks=task_responses,
            total=total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        logger.error(f"Failed to list tasks: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{task_id}")
async def cancel_task(
    task_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    取消正在运行的任务
    """
    try:
        task = await db.get_task_by_id(task_id)
        
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        # 验证权限
        if task['user_id'] != current_user['id']:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # 取消任务
        success = cancel_task_pipeline(task_id)
        
        if success:
            return {"message": "Task cancelled successfully"}
        else:
            raise HTTPException(status_code=400, detail="Failed to cancel task")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to cancel task: {e}")
        raise HTTPException(status_code=500, detail=str(e))

