"""
背景移除服务
支持 Remove.bg API 和本地 rembg 处理
"""
from typing import Optional
import httpx
from io import BytesIO
from PIL import Image
from loguru import logger

# 本地处理备选
try:
    from rembg import remove as rembg_remove
    REMBG_AVAILABLE = True
except ImportError:
    REMBG_AVAILABLE = False
    logger.warning("rembg not installed, falling back to Remove.bg API only")

from app.core.config import settings


class BackgroundRemovalService:
    """背景移除服务"""
    
    def __init__(self):
        """初始化服务"""
        self.api_key = settings.REMOVEBG_API_KEY
        self.api_url = "https://api.remove.bg/v1.0/removebg"
        self.use_local = REMBG_AVAILABLE and not self.api_key
        
        if self.use_local:
            logger.info("Using local rembg for background removal")
        else:
            logger.info("Using Remove.bg API for background removal")
    
    async def remove_background(self, image_data: bytes) -> bytes:
        """
        移除图片背景
        
        Args:
            image_data: 原始图片的二进制数据
        
        Returns:
            移除背景后的图片（PNG格式，带透明通道）
        
        Raises:
            Exception: 处理失败时抛出异常
        """
        try:
            if self.use_local or not self.api_key:
                return await self._remove_background_local(image_data)
            else:
                return await self._remove_background_api(image_data)
        
        except Exception as e:
            logger.error(f"Background removal failed: {e}")
            # 如果API失败且有本地备选，尝试本地处理
            if not self.use_local and REMBG_AVAILABLE:
                logger.info("Falling back to local rembg processing")
                return await self._remove_background_local(image_data)
            raise
    
    async def _remove_background_api(self, image_data: bytes) -> bytes:
        """
        使用 Remove.bg API 移除背景
        
        Args:
            image_data: 图片二进制数据
        
        Returns:
            处理后的图片数据
        """
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                self.api_url,
                files={'image_file': image_data},
                data={'size': 'auto'},  # 自动选择尺寸
                headers={'X-Api-Key': self.api_key}
            )
            
            if response.status_code == 200:
                logger.info("Background removed successfully via API")
                return response.content
            else:
                error_msg = f"Remove.bg API error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                raise Exception(error_msg)
    
    async def _remove_background_local(self, image_data: bytes) -> bytes:
        """
        使用本地 rembg 移除背景
        
        Args:
            image_data: 图片二进制数据
        
        Returns:
            处理后的图片数据
        """
        if not REMBG_AVAILABLE:
            raise Exception("rembg is not available for local processing")
        
        # 加载图片
        input_image = Image.open(BytesIO(image_data))
        
        # 移除背景
        output_image = rembg_remove(input_image)
        
        # 转换为字节
        output_buffer = BytesIO()
        output_image.save(output_buffer, format='PNG')
        output_bytes = output_buffer.getvalue()
        
        logger.info("Background removed successfully via local rembg")
        return output_bytes
    
    @staticmethod
    def validate_image(image_data: bytes) -> bool:
        """
        验证图片是否有效
        
        Args:
            image_data: 图片二进制数据
        
        Returns:
            是否为有效图片
        """
        try:
            img = Image.open(BytesIO(image_data))
            img.verify()
            return True
        except Exception as e:
            logger.error(f"Image validation failed: {e}")
            return False
    
    @staticmethod
    def get_image_info(image_data: bytes) -> dict:
        """
        获取图片信息
        
        Args:
            image_data: 图片二进制数据
        
        Returns:
            包含宽度、高度、格式等信息的字典
        """
        img = Image.open(BytesIO(image_data))
        return {
            'width': img.width,
            'height': img.height,
            'format': img.format,
            'mode': img.mode
        }


# 全局实例
bg_removal_service = BackgroundRemovalService()

