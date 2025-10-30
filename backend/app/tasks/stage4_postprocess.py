"""
阶段4：视频后处理任务
"""
from celery import Task
from loguru import logger
from typing import Dict
import tempfile
import os

from app.core.celery_app import celery_app
from app.core.database import db
from app.core.storage import storage
from app.utils.video_processor import video_processor


class PostProcessTask(Task):
    """后处理任务类"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """任务失败回调"""
        logger.error(f"Post-process task failed: {exc}")


@celery_app.task(
    bind=True,
    base=PostProcessTask,
    name='stage4.postprocess',
    max_retries=1,
    default_retry_delay=30
)
def postprocess_video_task(self, prev_result: Dict) -> dict:
    """
    阶段4：视频后处理（增强、格式转换、生成缩略图）
    
    Args:
        prev_result: 上一阶段的结果（包含generated_video_url）
    
    Returns:
        包含最终视频URL的字典
    """
    task_id = prev_result['task_id']
    generated_video_url = prev_result['generated_video_url']
    
    temp_dir = None
    
    try:
        logger.info(f"[Stage 4] Starting post-processing for task {task_id}")
        
        # 更新任务状态
        db.update_task_status(
            task_id=task_id,
            status='processing',
            current_stage=4,
            progress_percentage=90
        )
        
        # 创建临时目录
        temp_dir = tempfile.mkdtemp(prefix='tiktok_video_')
        logger.debug(f"Using temp directory: {temp_dir}")
        
        # 1. 下载生成的视频
        logger.debug("Downloading generated video...")
        video_data = storage.download_file(generated_video_url)
        
        # 保存到临时文件
        input_path = os.path.join(temp_dir, 'input.mp4')
        with open(input_path, 'wb') as f:
            f.write(video_data)
        
        # 2. 视频增强处理
        logger.debug("Enhancing video quality...")
        enhanced_path = os.path.join(temp_dir, 'enhanced.mp4')
        
        success = video_processor.enhance_video(
            input_path=input_path,
            output_path=enhanced_path,
            saturation=1.2,  # 增加饱和度（TikTok风格）
            contrast=1.1,    # 增加对比度
            brightness=0.0,
            crf=23,          # 高质量
            preset='medium'
        )
        
        if not success:
            logger.warning("Video enhancement failed, using original")
            enhanced_path = input_path
        
        # 3. 转换为TikTok标准格式
        logger.debug("Converting to TikTok format...")
        final_path = os.path.join(temp_dir, 'final.mp4')
        
        success = video_processor.convert_to_tiktok_format(
            input_path=enhanced_path,
            output_path=final_path
        )
        
        if not success:
            logger.warning("Format conversion failed, using enhanced version")
            final_path = enhanced_path
        
        # 4. 生成缩略图
        logger.debug("Generating thumbnail...")
        thumbnail_path = os.path.join(temp_dir, 'thumbnail.jpg')
        
        video_processor.generate_thumbnail(
            video_path=final_path,
            output_path=thumbnail_path,
            time_position="00:00:02"
        )
        
        # 5. 上传最终视频
        logger.debug("Uploading final video...")
        with open(final_path, 'rb') as f:
            final_video_data = f.read()
        
        final_video_url = storage.upload_file(
            file_data=final_video_data,
            folder='final',
            filename=f'final_{task_id}.mp4',
            content_type='video/mp4'
        )
        
        # 6. 上传缩略图
        thumbnail_url = None
        if os.path.exists(thumbnail_path):
            with open(thumbnail_path, 'rb') as f:
                thumbnail_data = f.read()
            
            thumbnail_url = storage.upload_file(
                file_data=thumbnail_data,
                folder='thumbnails',
                filename=f'thumb_{task_id}.jpg',
                content_type='image/jpeg'
            )
            logger.debug(f"Thumbnail uploaded: {thumbnail_url}")
        
        # 7. 获取视频元数据
        video_info = video_processor.get_video_info(final_path)
        logger.debug(f"Video info: {video_info}")
        
        # 8. 更新视频记录
        video = db.get_video_by_task_id(task_id)
        
        update_data = {
            'final_video_url': final_video_url,
            'thumbnail_url': thumbnail_url,
            'metadata': {
                **(video.get('metadata', {})),
                'duration': video_info.get('duration', 0),
                'file_size': video_info.get('size', 0),
                'resolution': f"{video_info.get('width', 0)}x{video_info.get('height', 0)}",
                'codec': video_info.get('codec', ''),
                'fps': video_info.get('fps', 0)
            }
        }
        
        db.update_video(video_id=video['id'], update_data=update_data)
        
        # 9. 更新任务状态为完成
        db.update_task_status(
            task_id=task_id,
            status='completed',
            current_stage=4,
            progress_percentage=100
        )
        
        logger.info(f"[Stage 4] Completed! Final video: {final_video_url}")
        
        return {
            'task_id': task_id,
            'final_video_url': final_video_url,
            'thumbnail_url': thumbnail_url,
            'video_info': video_info,
            'status': 'completed'
        }
    
    except Exception as exc:
        logger.error(f"[Stage 4] Error: {exc}")
        
        db.update_task_status(
            task_id=task_id,
            status='failed',
            error_message=f"Post-processing failed: {str(exc)}"
        )
        raise
    
    finally:
        # 清理临时文件
        if temp_dir and os.path.exists(temp_dir):
            import shutil
            try:
                shutil.rmtree(temp_dir)
                logger.debug(f"Cleaned up temp directory: {temp_dir}")
            except Exception as e:
                logger.warning(f"Failed to cleanup temp directory: {e}")

