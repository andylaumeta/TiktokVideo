"""
应用配置模块
使用 Pydantic Settings 管理环境变量
"""
from typing import Optional, List
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置类"""
    
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=True
    )
    
    # ==================== 基础配置 ====================
    ENVIRONMENT: str = "development"
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    FRONTEND_URL: str = "http://localhost:5173"
    
    # ==================== Supabase ====================
    SUPABASE_URL: str
    SUPABASE_KEY: str  # anon key for frontend
    SUPABASE_SERVICE_KEY: str  # service role key for backend
    
    # ==================== Redis ====================
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    
    # ==================== AI 服务 ====================
    # Remove.bg
    REMOVEBG_API_KEY: Optional[str] = None
    
    # Google Cloud
    GOOGLE_CLOUD_PROJECT: Optional[str] = None
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None
    
    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_ORG_ID: Optional[str] = None
    
    # ==================== 云存储 ====================
    STORAGE_PROVIDER: str = "s3"  # s3 or oss
    
    # AWS S3
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: Optional[str] = None
    
    # 阿里云 OSS
    OSS_ACCESS_KEY_ID: Optional[str] = None
    OSS_ACCESS_KEY_SECRET: Optional[str] = None
    OSS_ENDPOINT: Optional[str] = None
    OSS_BUCKET_NAME: Optional[str] = None
    
    # ==================== 安全配置 ====================
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7天
    
    # ==================== Celery ====================
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # ==================== 任务配置 ====================
    VIDEO_DURATION: int = 15
    VIDEO_RESOLUTION: str = "1080x1920"
    VIDEO_ASPECT_RATIO: str = "9:16"
    VIDEO_QUALITY: str = "high"
    TASK_TIMEOUT: int = 600  # 10分钟
    MAX_CONCURRENT_TASKS: int = 5
    
    # ==================== 日志配置 ====================
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None
    
    # ==================== CORS ====================
    @property
    def CORS_ORIGINS(self) -> List[str]:
        """允许的跨域来源"""
        return [
            self.FRONTEND_URL,
            "http://localhost:5173",
            "http://localhost:3000",
        ]
    
    @field_validator('ENVIRONMENT')
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """验证环境配置"""
        allowed = ['development', 'production', 'staging']
        if v not in allowed:
            raise ValueError(f'ENVIRONMENT must be one of {allowed}')
        return v


# 全局配置实例
settings = Settings()

