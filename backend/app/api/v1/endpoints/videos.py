"""
视频管理接口
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from loguru import logger
from typing import Optional

from app.core.database import db
from app.schemas.video import VideoResponse, VideoListResponse
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    获取视频详情
    """
    try:
        video = await db.get_video_by_id(video_id)
        
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        
        # 验证权限
        if video['user_id'] != current_user['id']:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # 增加观看次数
        await db.increment_video_stat(video_id, stat_type='view')
        
        return VideoResponse(**video)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=VideoListResponse)
async def list_user_videos(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """
    获取当前用户的视频列表
    """
    try:
        user_id = current_user['id']
        offset = (page - 1) * page_size
        
        videos = await db.get_user_videos(
            user_id=user_id,
            limit=page_size,
            offset=offset
        )
        
        total = len(videos)
        video_responses = [VideoResponse(**video) for video in videos]
        
        return VideoListResponse(
            videos=video_responses,
            total=total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        logger.error(f"Failed to list videos: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{video_id}")
async def delete_video(
    video_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    删除视频（软删除）
    """
    try:
        video = await db.get_video_by_id(video_id)
        
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        
        # 验证权限
        if video['user_id'] != current_user['id']:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # 软删除
        success = await db.soft_delete_video(video_id)
        
        if success:
            return {"message": "Video deleted successfully"}
        else:
            raise HTTPException(status_code=400, detail="Failed to delete video")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{video_id}/download")
async def track_download(
    video_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    记录视频下载
    """
    try:
        video = await db.get_video_by_id(video_id)
        
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        
        # 增加下载次数
        await db.increment_video_stat(video_id, stat_type='download')
        
        # 记录操作日志
        await db.log_activity(
            user_id=current_user['id'],
            action='download',
            resource_type='video',
            resource_id=video_id
        )
        
        return {"message": "Download tracked"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to track download: {e}")
        raise HTTPException(status_code=500, detail=str(e))

