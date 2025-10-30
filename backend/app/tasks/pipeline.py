"""
主流水线：编排所有阶段
"""
from celery import chain, group
from loguru import logger

from app.core.celery_app import celery_app
from app.core.database import db
from app.tasks.stage1_remove_bg import remove_background_task
from app.tasks.stage2_tryon import virtual_tryon_task
from app.tasks.stage3_video_gen import generate_video_task
from app.tasks.stage4_postprocess import postprocess_video_task


@celery_app.task(name='pipeline.create_video')
def create_video_pipeline(
    user_id: str,
    image_url: str,
    template_id: str,
    metadata: dict = None
) -> str:
    """
    创建视频生成流水线
    
    Args:
        user_id: 用户ID
        image_url: 原始图片URL
        template_id: 运镜模板ID
        metadata: 额外元数据（产品类型等）
    
    Returns:
        任务ID
    """
    try:
        logger.info(f"Creating video pipeline for user {user_id}")
        
        # 1. 创建任务记录
        task = db.create_task(
            user_id=user_id,
            celery_task_id=""  # 稍后更新
        )
        
        task_id = task['id']
        logger.info(f"Task created: {task_id}")
        
        # 2. 创建视频记录
        video_data = {
            'task_id': task_id,
            'user_id': user_id,
            'template_id': template_id,
            'original_image_url': image_url,
            'metadata': metadata or {}
        }
        
        video = db.create_video(video_data)
        logger.info(f"Video record created: {video['id']}")
        
        # 3. 检查用户积分
        user = db.get_user_by_id(user_id)
        if user['credits'] < 1:
            db.update_task_status(task_id, 'failed', error_message='Insufficient credits')
            raise ValueError("Insufficient credits")
        
        # 4. 扣除积分
        success = db.deduct_credits(user_id, amount=1)
        if not success:
            db.update_task_status(task_id, 'failed', error_message='Credit deduction failed')
            raise ValueError("Credit deduction failed")
        
        # 5. 构建任务链（4个阶段顺序执行）
        workflow = chain(
            # 阶段1: 背景移除
            remove_background_task.s(task_id, image_url),
            
            # 阶段2: 虚拟试穿
            virtual_tryon_task.s(),
            
            # 阶段3: 视频生成
            generate_video_task.s(template_id),
            
            # 阶段4: 后处理
            postprocess_video_task.s()
        )
        
        # 6. 启动异步任务
        result = workflow.apply_async()
        
        # 7. 更新 Celery 任务ID
        db.update_task_status(
            task_id=task_id,
            status='pending',
            current_stage=0
        )
        
        # 更新任务记录中的 celery_task_id
        # 注意：这里需要获取 chain 的 ID
        # result.id 是最后一个任务的ID，我们需要第一个任务的ID
        # 简化处理：使用 task_id 作为关联
        
        logger.info(f"Pipeline started for task {task_id}")
        logger.info(f"Celery chain ID: {result.id}")
        
        # 记录用户操作
        db.log_activity(
            user_id=user_id,
            action='generate',
            resource_type='video',
            resource_id=video['id'],
            metadata={'template_id': template_id}
        )
        
        return task_id
    
    except Exception as e:
        logger.error(f"Failed to create pipeline: {e}")
        raise


@celery_app.task(name='pipeline.cancel_task')
def cancel_task_pipeline(task_id: str) -> bool:
    """
    取消正在运行的任务
    
    Args:
        task_id: 任务ID
    
    Returns:
        是否成功取消
    """
    try:
        task = db.get_task_by_id(task_id)
        
        if not task:
            logger.warning(f"Task {task_id} not found")
            return False
        
        if task['status'] in ['completed', 'failed', 'cancelled']:
            logger.warning(f"Task {task_id} already in terminal state: {task['status']}")
            return False
        
        # 撤销 Celery 任务
        celery_task_id = task.get('celery_task_id')
        if celery_task_id:
            celery_app.control.revoke(celery_task_id, terminate=True)
            logger.info(f"Celery task {celery_task_id} revoked")
        
        # 更新状态
        db.update_task_status(
            task_id=task_id,
            status='cancelled',
            error_message='Cancelled by user'
        )
        
        logger.info(f"Task {task_id} cancelled successfully")
        return True
    
    except Exception as e:
        logger.error(f"Failed to cancel task: {e}")
        return False

