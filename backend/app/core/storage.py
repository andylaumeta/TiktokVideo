"""
云存储服务封装
支持 AWS S3 和阿里云 OSS
"""
from typing import Optional, BinaryIO
from abc import ABC, abstractmethod
import os
from datetime import datetime, timedelta
from loguru import logger

import boto3
from botocore.exceptions import ClientError
import oss2

from app.core.config import settings


class StorageProvider(ABC):
    """存储提供商抽象基类"""
    
    @abstractmethod
    async def upload_file(self, file_data: bytes, object_name: str, content_type: Optional[str] = None) -> str:
        """上传文件"""
        pass
    
    @abstractmethod
    async def download_file(self, object_name: str) -> bytes:
        """下载文件"""
        pass
    
    @abstractmethod
    async def delete_file(self, object_name: str) -> bool:
        """删除文件"""
        pass
    
    @abstractmethod
    def generate_presigned_url(self, object_name: str, expires_in: int = 3600) -> str:
        """生成预签名URL"""
        pass


class S3StorageProvider(StorageProvider):
    """AWS S3 存储提供商"""
    
    def __init__(self):
        """初始化 S3 客户端"""
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket_name = settings.S3_BUCKET_NAME
        logger.info(f"S3 client initialized for bucket: {self.bucket_name}")
    
    async def upload_file(self, file_data: bytes, object_name: str, content_type: Optional[str] = None) -> str:
        """上传文件到 S3"""
        try:
            extra_args = {}
            if content_type:
                extra_args['ContentType'] = content_type
            
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=object_name,
                Body=file_data,
                **extra_args
            )
            
            # 返回公共URL
            url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{object_name}"
            logger.info(f"File uploaded to S3: {object_name}")
            return url
        
        except ClientError as e:
            logger.error(f"S3 upload failed: {e}")
            raise
    
    async def download_file(self, object_name: str) -> bytes:
        """从 S3 下载文件"""
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=object_name
            )
            return response['Body'].read()
        except ClientError as e:
            logger.error(f"S3 download failed: {e}")
            raise
    
    async def delete_file(self, object_name: str) -> bool:
        """从 S3 删除文件"""
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=object_name
            )
            logger.info(f"File deleted from S3: {object_name}")
            return True
        except ClientError as e:
            logger.error(f"S3 delete failed: {e}")
            return False
    
    def generate_presigned_url(self, object_name: str, expires_in: int = 3600) -> str:
        """生成 S3 预签名URL"""
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': object_name
                },
                ExpiresIn=expires_in
            )
            return url
        except ClientError as e:
            logger.error(f"S3 presigned URL generation failed: {e}")
            raise


class OSSStorageProvider(StorageProvider):
    """阿里云 OSS 存储提供商"""
    
    def __init__(self):
        """初始化 OSS 客户端"""
        auth = oss2.Auth(
            settings.OSS_ACCESS_KEY_ID,
            settings.OSS_ACCESS_KEY_SECRET
        )
        self.bucket = oss2.Bucket(
            auth,
            settings.OSS_ENDPOINT,
            settings.OSS_BUCKET_NAME
        )
        self.bucket_name = settings.OSS_BUCKET_NAME
        logger.info(f"OSS client initialized for bucket: {self.bucket_name}")
    
    async def upload_file(self, file_data: bytes, object_name: str, content_type: Optional[str] = None) -> str:
        """上传文件到 OSS"""
        try:
            headers = {}
            if content_type:
                headers['Content-Type'] = content_type
            
            self.bucket.put_object(object_name, file_data, headers=headers)
            
            # 返回公共URL
            url = f"https://{self.bucket_name}.{settings.OSS_ENDPOINT}/{object_name}"
            logger.info(f"File uploaded to OSS: {object_name}")
            return url
        
        except Exception as e:
            logger.error(f"OSS upload failed: {e}")
            raise
    
    async def download_file(self, object_name: str) -> bytes:
        """从 OSS 下载文件"""
        try:
            result = self.bucket.get_object(object_name)
            return result.read()
        except Exception as e:
            logger.error(f"OSS download failed: {e}")
            raise
    
    async def delete_file(self, object_name: str) -> bool:
        """从 OSS 删除文件"""
        try:
            self.bucket.delete_object(object_name)
            logger.info(f"File deleted from OSS: {object_name}")
            return True
        except Exception as e:
            logger.error(f"OSS delete failed: {e}")
            return False
    
    def generate_presigned_url(self, object_name: str, expires_in: int = 3600) -> str:
        """生成 OSS 预签名URL"""
        try:
            url = self.bucket.sign_url('GET', object_name, expires_in)
            return url
        except Exception as e:
            logger.error(f"OSS presigned URL generation failed: {e}")
            raise


class StorageService:
    """统一存储服务接口"""
    
    def __init__(self, provider: Optional[str] = None):
        """
        初始化存储服务
        
        Args:
            provider: 存储提供商 ('s3' 或 'oss')，默认使用配置中的值
        """
        provider = provider or settings.STORAGE_PROVIDER
        
        if provider == 's3':
            self.provider = S3StorageProvider()
        elif provider == 'oss':
            self.provider = OSSStorageProvider()
        else:
            raise ValueError(f"Unsupported storage provider: {provider}")
        
        logger.info(f"Storage service initialized with provider: {provider}")
    
    async def upload_file(
        self,
        file_data: bytes,
        folder: str,
        filename: str,
        content_type: Optional[str] = None
    ) -> str:
        """
        上传文件
        
        Args:
            file_data: 文件二进制数据
            folder: 文件夹路径（如 'uploads', 'videos'）
            filename: 文件名
            content_type: MIME类型
        
        Returns:
            文件的公共URL
        """
        # 生成带时间戳的对象名
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        object_name = f"{folder}/{timestamp}_{filename}"
        
        return await self.provider.upload_file(file_data, object_name, content_type)
    
    async def download_file(self, object_name: str) -> bytes:
        """下载文件"""
        return await self.provider.download_file(object_name)
    
    async def delete_file(self, url: str) -> bool:
        """
        删除文件
        
        Args:
            url: 文件的完整URL
        
        Returns:
            是否删除成功
        """
        # 从URL提取对象名
        object_name = self._extract_object_name_from_url(url)
        return await self.provider.delete_file(object_name)
    
    def generate_presigned_url(self, url: str, expires_in: int = 3600) -> str:
        """
        生成临时访问URL
        
        Args:
            url: 文件的完整URL
            expires_in: 过期时间（秒）
        
        Returns:
            预签名URL
        """
        object_name = self._extract_object_name_from_url(url)
        return self.provider.generate_presigned_url(object_name, expires_in)
    
    @staticmethod
    def _extract_object_name_from_url(url: str) -> str:
        """从完整URL中提取对象名"""
        # 简化处理：提取域名后的路径部分
        parts = url.split('/')
        # 通常格式：https://bucket.s3.region.amazonaws.com/folder/file.ext
        return '/'.join(parts[3:]) if len(parts) > 3 else parts[-1]
    
    @staticmethod
    def get_content_type(filename: str) -> str:
        """根据文件名推断 Content-Type"""
        ext = filename.lower().split('.')[-1]
        
        content_types = {
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'gif': 'image/gif',
            'webp': 'image/webp',
            'mp4': 'video/mp4',
            'mov': 'video/quicktime',
            'avi': 'video/x-msvideo',
            'json': 'application/json',
            'txt': 'text/plain'
        }
        
        return content_types.get(ext, 'application/octet-stream')


# 全局存储服务实例
storage = StorageService()

