"""
Celery 应用配置
"""
from celery import Celery
from loguru import logger

from app.core.config import settings

# 创建 Celery 应用
celery_app = Celery(
    "tiktok_video_generator",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        'app.tasks.pipeline',
        'app.tasks.stage1_remove_bg',
        'app.tasks.stage2_tryon',
        'app.tasks.stage3_video_gen',
        'app.tasks.stage4_postprocess'
    ]
)

# Celery 配置
celery_app.conf.update(
    # 任务序列化
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    
    # 时区
    timezone='UTC',
    enable_utc=True,
    
    # 任务追踪
    task_track_started=True,
    task_time_limit=settings.TASK_TIMEOUT,  # 硬超时
    task_soft_time_limit=settings.TASK_TIMEOUT - 60,  # 软超时（提前1分钟）
    
    # 结果过期时间
    result_expires=3600,  # 1小时
    
    # 任务重试
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    
    # Worker 配置
    worker_prefetch_multiplier=1,  # 每次只取一个任务
    worker_max_tasks_per_child=50,  # 每个worker处理50个任务后重启
    
    # 并发控制
    worker_concurrency=settings.MAX_CONCURRENT_TASKS,
    
    # 任务路由（可选）
    task_routes={
        'app.tasks.stage1_remove_bg.*': {'queue': 'image_processing'},
        'app.tasks.stage2_tryon.*': {'queue': 'ai_generation'},
        'app.tasks.stage3_video_gen.*': {'queue': 'ai_generation'},
        'app.tasks.stage4_postprocess.*': {'queue': 'video_processing'},
    },
    
    # 任务优先级
    task_default_priority=5,
    
    # 日志
    worker_redirect_stdouts=True,
    worker_redirect_stdouts_level='INFO'
)

logger.info("Celery app configured successfully")


# Celery 信号处理（可选）
from celery.signals import task_prerun, task_postrun, task_failure


@task_prerun.connect
def task_prerun_handler(sender=None, task_id=None, task=None, **kwargs):
    """任务开始前的处理"""
    logger.info(f"Task started: {task.name} [{task_id}]")


@task_postrun.connect
def task_postrun_handler(sender=None, task_id=None, task=None, **kwargs):
    """任务完成后的处理"""
    logger.info(f"Task completed: {task.name} [{task_id}]")


@task_failure.connect
def task_failure_handler(sender=None, task_id=None, exception=None, **kwargs):
    """任务失败处理"""
    logger.error(f"Task failed: {sender.name} [{task_id}] - {exception}")

