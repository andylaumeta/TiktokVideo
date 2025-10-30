"""
阶段2：虚拟试穿任务
"""
from celery import Task
from loguru import logger
from typing import Dict

from app.core.celery_app import celery_app
from app.core.database import db
from app.core.storage import storage
from app.services.ai.virtual_tryon import tryon_service


class VirtualTryonTask(Task):
    """虚拟试穿任务类"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """任务失败回调"""
        logger.error(f"Virtual tryon task failed: {exc}")


@celery_app.task(
    bind=True,
    base=VirtualTryonTask,
    name='stage2.virtual_tryon',
    max_retries=2,
    default_retry_delay=60
)
def virtual_tryon_task(self, prev_result: Dict) -> dict:
    """
    阶段2：生成虚拟试穿图片
    
    Args:
        prev_result: 上一阶段的结果（包含extracted_image_url）
    
    Returns:
        包含试穿图片URLs的字典
    """
    task_id = prev_result['task_id']
    extracted_image_url = prev_result['extracted_image_url']
    
    try:
        logger.info(f"[Stage 2] Starting virtual tryon for task {task_id}")
        
        # 更新任务状态
        db.update_task_status(
            task_id=task_id,
            status='processing',
            current_stage=2,
            progress_percentage=50
        )
        
        # 1. 下载提取后的产品图
        logger.debug(f"Downloading extracted image: {extracted_image_url}")
        product_image = storage.download_file(extracted_image_url)
        
        # 2. 获取视频信息以确定产品类型
        video = db.get_video_by_task_id(task_id)
        product_type = video.get('metadata', {}).get('product_type', 'clothing')
        
        # 3. 生成虚拟试穿图（3张不同角度）
        logger.debug(f"Generating tryon images for {product_type}...")
        tryon_images = tryon_service.generate_tryon_images(
            product_image=product_image,
            product_type=product_type,
            num_images=3,
            ethnicity="Asian",
            pose_variations=True
        )
        
        # 4. 上传所有试穿图
        tryon_urls = []
        for idx, img_data in enumerate(tryon_images):
            url = storage.upload_file(
                file_data=img_data,
                folder='tryon',
                filename=f'tryon_{task_id}_{idx}.png',
                content_type='image/png'
            )
            tryon_urls.append(url)
            logger.debug(f"Uploaded tryon image {idx+1}/3: {url}")
        
        # 5. 更新视频记录
        db.update_video(
            video_id=video['id'],
            update_data={'tryon_images_urls': tryon_urls}
        )
        
        logger.info(f"[Stage 2] Completed: Generated {len(tryon_urls)} tryon images")
        
        return {
            'task_id': task_id,
            'extracted_image_url': extracted_image_url,
            'tryon_images_urls': tryon_urls,
            'stage': 2
        }
    
    except Exception as exc:
        logger.error(f"[Stage 2] Error: {exc}")
        
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying... (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=exc)
        else:
            db.update_task_status(
                task_id=task_id,
                status='failed',
                error_message=f"Virtual tryon failed: {str(exc)}"
            )
            raise

