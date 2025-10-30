"""
数据库连接和管理模块
使用 Supabase 作为 PostgreSQL 数据库
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from supabase import create_client, Client
from loguru import logger

from app.core.config import settings


class DatabaseManager:
    """Supabase 数据库管理器"""
    
    def __init__(self):
        """初始化 Supabase 客户端"""
        self.client: Client = create_client(
            supabase_url=settings.SUPABASE_URL,
            supabase_key=settings.SUPABASE_SERVICE_KEY  # 使用 service role key 以获得完整权限
        )
        logger.info("Supabase client initialized successfully")
    
    # ==================== 用户操作 ====================
    
    async def create_user(self, email: str, password_hash: str, full_name: Optional[str] = None) -> Dict[str, Any]:
        """创建新用户"""
        try:
            response = self.client.table('users').insert({
                'email': email,
                'password_hash': password_hash,
                'full_name': full_name
            }).execute()
            
            logger.info(f"User created: {email}")
            return response.data[0] if response.data else {}
        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            raise
    
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """根据邮箱查询用户"""
        try:
            response = self.client.table('users').select('*').eq('email', email).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get user by email: {e}")
            return None
    
    async def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """根据ID查询用户"""
        try:
            response = self.client.table('users').select('*').eq('id', user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get user by id: {e}")
            return None
    
    async def update_user_credits(self, user_id: str, credits: int) -> bool:
        """更新用户积分"""
        try:
            self.client.table('users').update({'credits': credits}).eq('id', user_id).execute()
            logger.info(f"User {user_id} credits updated to {credits}")
            return True
        except Exception as e:
            logger.error(f"Failed to update user credits: {e}")
            return False
    
    async def deduct_credits(self, user_id: str, amount: int = 1) -> bool:
        """扣除用户积分（调用数据库函数）"""
        try:
            result = self.client.rpc('deduct_user_credits', {
                'user_uuid': user_id,
                'amount': amount
            }).execute()
            return result.data if result.data else False
        except Exception as e:
            logger.error(f"Failed to deduct credits: {e}")
            return False
    
    # ==================== 任务操作 ====================
    
    async def create_task(self, user_id: str, celery_task_id: str) -> Dict[str, Any]:
        """创建新任务"""
        try:
            response = self.client.table('tasks').insert({
                'user_id': user_id,
                'celery_task_id': celery_task_id,
                'status': 'pending',
                'current_stage': 0,
                'started_at': datetime.utcnow().isoformat()
            }).execute()
            
            task = response.data[0] if response.data else {}
            logger.info(f"Task created: {task.get('id')}")
            return task
        except Exception as e:
            logger.error(f"Failed to create task: {e}")
            raise
    
    async def get_task_by_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        """根据ID查询任务"""
        try:
            response = self.client.table('tasks').select('*').eq('id', task_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get task: {e}")
            return None
    
    async def get_task_by_celery_id(self, celery_task_id: str) -> Optional[Dict[str, Any]]:
        """根据 Celery 任务ID查询"""
        try:
            response = self.client.table('tasks').select('*').eq('celery_task_id', celery_task_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get task by celery_id: {e}")
            return None
    
    async def update_task_status(
        self,
        task_id: str,
        status: str,
        current_stage: Optional[int] = None,
        progress_percentage: Optional[int] = None,
        error_message: Optional[str] = None
    ) -> bool:
        """更新任务状态"""
        try:
            update_data = {'status': status}
            
            if current_stage is not None:
                update_data['current_stage'] = current_stage
                update_data['progress_percentage'] = int((current_stage / 4) * 100)
            
            if progress_percentage is not None:
                update_data['progress_percentage'] = progress_percentage
            
            if error_message:
                update_data['error_message'] = error_message
            
            if status == 'completed':
                update_data['completed_at'] = datetime.utcnow().isoformat()
            
            self.client.table('tasks').update(update_data).eq('id', task_id).execute()
            logger.info(f"Task {task_id} updated: {status}")
            return True
        except Exception as e:
            logger.error(f"Failed to update task status: {e}")
            return False
    
    async def get_user_tasks(
        self,
        user_id: str,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """获取用户的任务列表"""
        try:
            query = self.client.table('tasks').select('*').eq('user_id', user_id)
            
            if status:
                query = query.eq('status', status)
            
            response = query.order('created_at', desc=True).range(offset, offset + limit - 1).execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get user tasks: {e}")
            return []
    
    # ==================== 视频操作 ====================
    
    async def create_video(self, video_data: Dict[str, Any]) -> Dict[str, Any]:
        """创建视频记录"""
        try:
            response = self.client.table('videos').insert(video_data).execute()
            video = response.data[0] if response.data else {}
            logger.info(f"Video created: {video.get('id')}")
            return video
        except Exception as e:
            logger.error(f"Failed to create video: {e}")
            raise
    
    async def update_video(self, video_id: str, update_data: Dict[str, Any]) -> bool:
        """更新视频记录"""
        try:
            self.client.table('videos').update(update_data).eq('id', video_id).execute()
            logger.info(f"Video {video_id} updated")
            return True
        except Exception as e:
            logger.error(f"Failed to update video: {e}")
            return False
    
    async def get_video_by_id(self, video_id: str) -> Optional[Dict[str, Any]]:
        """根据ID查询视频"""
        try:
            response = self.client.table('videos').select('*').eq('id', video_id).eq('is_deleted', False).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get video: {e}")
            return None
    
    async def get_video_by_task_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        """根据任务ID查询视频"""
        try:
            response = self.client.table('videos').select('*').eq('task_id', task_id).eq('is_deleted', False).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get video by task_id: {e}")
            return None
    
    async def get_user_videos(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """获取用户的视频列表"""
        try:
            response = self.client.table('videos').select('*').eq('user_id', user_id).eq('is_deleted', False).order('created_at', desc=True).range(offset, offset + limit - 1).execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get user videos: {e}")
            return []
    
    async def soft_delete_video(self, video_id: str) -> bool:
        """软删除视频"""
        try:
            self.client.table('videos').update({'is_deleted': True}).eq('id', video_id).execute()
            logger.info(f"Video {video_id} soft deleted")
            return True
        except Exception as e:
            logger.error(f"Failed to delete video: {e}")
            return False
    
    async def increment_video_stat(self, video_id: str, stat_type: str = 'view') -> bool:
        """增加视频统计计数（view_count 或 download_count）"""
        try:
            column = f"{stat_type}_count"
            # 使用 RPC 或直接更新
            video = await self.get_video_by_id(video_id)
            if video:
                new_count = video.get(column, 0) + 1
                self.client.table('videos').update({column: new_count}).eq('id', video_id).execute()
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to increment video stat: {e}")
            return False
    
    # ==================== 模板操作 ====================
    
    async def get_all_templates(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """获取所有模板"""
        try:
            query = self.client.table('templates').select('*')
            
            if active_only:
                query = query.eq('is_active', True)
            
            response = query.order('sort_order').execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get templates: {e}")
            return []
    
    async def get_template_by_id(self, template_id: str) -> Optional[Dict[str, Any]]:
        """根据ID查询模板"""
        try:
            response = self.client.table('templates').select('*').eq('id', template_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get template: {e}")
            return None
    
    async def increment_template_usage(self, template_id: str) -> bool:
        """增加模板使用次数"""
        try:
            template = await self.get_template_by_id(template_id)
            if template:
                new_count = template.get('usage_count', 0) + 1
                self.client.table('templates').update({'usage_count': new_count}).eq('id', template_id).execute()
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to increment template usage: {e}")
            return False
    
    # ==================== 日志操作 ====================
    
    async def log_activity(
        self,
        user_id: str,
        action: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """记录用户操作日志"""
        try:
            self.client.table('activity_logs').insert({
                'user_id': user_id,
                'action': action,
                'resource_type': resource_type,
                'resource_id': resource_id,
                'metadata': metadata
            }).execute()
            return True
        except Exception as e:
            logger.error(f"Failed to log activity: {e}")
            return False


# 全局数据库实例
db = DatabaseManager()

