"""
阶段1：背景移除任务
"""
from celery import Task
from loguru import logger
import tempfile
import os

from app.core.celery_app import celery_app
from app.core.database import db
from app.core.storage import storage
from app.services.ai.background_removal import bg_removal_service


class RemoveBackgroundTask(Task):
    """背景移除任务类"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """任务失败回调"""
        logger.error(f"Background removal task failed: {exc}")
        
        # 更新数据库状态
        if args and len(args) > 0:
            db_task_id = args[0]
            db.update_task_status(
                task_id=db_task_id,
                status='failed',
                error_message=str(exc)
            )


@celery_app.task(
    bind=True,
    base=RemoveBackgroundTask,
    name='stage1.remove_background',
    max_retries=3,
    default_retry_delay=30
)
def remove_background_task(self, task_id: str, image_url: str) -> dict:
    """
    阶段1：移除产品图片背景
    
    Args:
        task_id: 数据库任务ID
        image_url: 原始图片URL
    
    Returns:
        包含提取后图片URL的字典
    """
    try:
        logger.info(f"[Stage 1] Starting background removal for task {task_id}")
        
        # 更新任务状态
        db.update_task_status(
            task_id=task_id,
            status='processing',
            current_stage=1,
            progress_percentage=25
        )
        
        # 1. 从存储下载原始图片
        logger.debug(f"Downloading image from: {image_url}")
        image_data = storage.download_file(image_url)
        
        # 2. 移除背景
        logger.debug("Removing background...")
        extracted_image = bg_removal_service.remove_background(image_data)
        
        # 3. 上传提取后的图片
        logger.debug("Uploading extracted image...")
        extracted_url = storage.upload_file(
            file_data=extracted_image,
            folder='extracted',
            filename=f'extracted_{task_id}.png',
            content_type='image/png'
        )
        
        # 4. 更新视频记录
        video = db.get_video_by_task_id(task_id)
        if video:
            db.update_video(
                video_id=video['id'],
                update_data={'extracted_image_url': extracted_url}
            )
        
        logger.info(f"[Stage 1] Completed: {extracted_url}")
        
        return {
            'task_id': task_id,
            'extracted_image_url': extracted_url,
            'stage': 1
        }
    
    except Exception as exc:
        logger.error(f"[Stage 1] Error: {exc}")
        
        # 重试逻辑
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying... (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=exc)
        else:
            # 最终失败
            db.update_task_status(
                task_id=task_id,
                status='failed',
                error_message=f"Background removal failed: {str(exc)}"
            )
            raise

