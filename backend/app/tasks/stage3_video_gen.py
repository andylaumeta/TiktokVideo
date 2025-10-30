"""
阶段3：视频生成任务
"""
from celery import Task
from loguru import logger
from typing import Dict

from app.core.celery_app import celery_app
from app.core.database import db
from app.core.storage import storage
from app.services.ai.video_generation import video_gen_service
from app.core.config import settings


class VideoGenerationTask(Task):
    """视频生成任务类"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """任务失败回调"""
        logger.error(f"Video generation task failed: {exc}")


@celery_app.task(
    bind=True,
    base=VideoGenerationTask,
    name='stage3.generate_video',
    max_retries=2,
    default_retry_delay=120,
    time_limit=600  # 10分钟硬超时
)
def generate_video_task(self, prev_result: Dict, template_id: str) -> dict:
    """
    阶段3：AI生成视频
    
    Args:
        prev_result: 上一阶段的结果（包含tryon_images_urls）
        template_id: 运镜模板ID
    
    Returns:
        包含生成视频URL的字典
    """
    task_id = prev_result['task_id']
    tryon_images_urls = prev_result['tryon_images_urls']
    
    try:
        logger.info(f"[Stage 3] Starting video generation for task {task_id}")
        
        # 更新任务状态
        db.update_task_status(
            task_id=task_id,
            status='processing',
            current_stage=3,
            progress_percentage=75
        )
        
        # 1. 获取模板配置
        template = db.get_template_by_id(template_id)
        if not template:
            raise ValueError(f"Template {template_id} not found")
        
        logger.debug(f"Using template: {template['name']}")
        
        # 2. 选择最佳试穿图（通常是第一张正面图）
        if not tryon_images_urls:
            raise ValueError("No tryon images available")
        
        best_image_url = tryon_images_urls[0]
        logger.debug(f"Using tryon image: {best_image_url}")
        
        # 3. 下载试穿图
        tryon_image = storage.download_file(best_image_url)
        
        # 4. 生成视频
        logger.info("Calling AI video generation service...")
        video_data = video_gen_service.generate_video(
            image=tryon_image,
            template=template,
            duration=settings.VIDEO_DURATION,
            prefer_sora=True  # 优先使用 Sora
        )
        
        # 5. 上传生成的视频
        video_url = storage.upload_file(
            file_data=video_data,
            folder='generated',
            filename=f'video_{task_id}.mp4',
            content_type='video/mp4'
        )
        
        logger.info(f"[Stage 3] Video uploaded: {video_url}")
        
        # 6. 更新视频记录
        video = db.get_video_by_task_id(task_id)
        db.update_video(
            video_id=video['id'],
            update_data={'generated_video_url': video_url}
        )
        
        # 7. 增加模板使用次数
        db.increment_template_usage(template_id)
        
        logger.info(f"[Stage 3] Completed successfully")
        
        return {
            'task_id': task_id,
            'generated_video_url': video_url,
            'template_id': template_id,
            'stage': 3
        }
    
    except Exception as exc:
        logger.error(f"[Stage 3] Error: {exc}")
        
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying... (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=exc)
        else:
            db.update_task_status(
                task_id=task_id,
                status='failed',
                error_message=f"Video generation failed: {str(exc)}"
            )
            raise

