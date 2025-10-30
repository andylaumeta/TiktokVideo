"""
虚拟试穿服务
使用 Google Imagen 3 生成模特试穿图
"""
from typing import List, Optional, Dict
from io import BytesIO
import base64
from loguru import logger

from google.cloud import aiplatform
from google.cloud.aiplatform.gapic.schema import predict

from app.core.config import settings
from app.services.ai.prompt_builder import prompt_builder


class VirtualTryonService:
    """虚拟试穿服务"""
    
    def __init__(self):
        """初始化 Google Cloud AI Platform"""
        if settings.GOOGLE_CLOUD_PROJECT:
            aiplatform.init(
                project=settings.GOOGLE_CLOUD_PROJECT,
                location="us-central1"  # Imagen 可用区域
            )
            logger.info(f"Google AI Platform initialized for project: {settings.GOOGLE_CLOUD_PROJECT}")
        else:
            logger.warning("GOOGLE_CLOUD_PROJECT not set, virtual tryon may not work")
    
    async def generate_tryon_images(
        self,
        product_image: bytes,
        product_type: str = "clothing",
        num_images: int = 3,
        ethnicity: str = "Asian",
        pose_variations: bool = True
    ) -> List[bytes]:
        """
        生成虚拟试穿图片
        
        Args:
            product_image: 产品图片（已抠图）
            product_type: 产品类型 ('clothing' 或 'shoes')
            num_images: 生成图片数量
            ethnicity: 模特人种
            pose_variations: 是否使用不同姿势
        
        Returns:
            生成的模特试穿图片列表
        """
        try:
            generated_images = []
            
            # 准备不同的姿势
            poses = ["confident", "walking", "turning"] if pose_variations else ["confident"]
            
            for i in range(num_images):
                pose = poses[i % len(poses)]
                
                # 构建提示词
                prompt = prompt_builder.build_tryon_prompt(
                    product_type=product_type,
                    ethnicity=ethnicity,
                    pose=pose,
                    lighting="studio"
                )
                
                # 调用 Imagen 3
                image_data = await self._call_imagen_api(
                    prompt=prompt,
                    reference_image=product_image
                )
                
                generated_images.append(image_data)
                logger.info(f"Generated tryon image {i+1}/{num_images}")
            
            return generated_images
        
        except Exception as e:
            logger.error(f"Virtual tryon generation failed: {e}")
            raise
    
    async def _call_imagen_api(
        self,
        prompt: str,
        reference_image: Optional[bytes] = None,
        negative_prompt: Optional[str] = None
    ) -> bytes:
        """
        调用 Google Imagen 3 API
        
        Args:
            prompt: 提示词
            reference_image: 参考图片（可选）
            negative_prompt: 负面提示词（可选）
        
        Returns:
            生成的图片数据
        """
        try:
            # 编码参考图片为 base64
            image_base64 = None
            if reference_image:
                image_base64 = base64.b64encode(reference_image).decode('utf-8')
            
            # 构建请求参数
            # 注意：以下是示例代码，实际 Imagen 3 API 可能有不同接口
            # 需要根据最新的 Google Cloud AI Platform SDK 调整
            
            # 使用 Vertex AI Imagen 模型
            endpoint = aiplatform.Endpoint(
                endpoint_name=f"projects/{settings.GOOGLE_CLOUD_PROJECT}/locations/us-central1/publishers/google/models/imagegeneration@006"
            )
            
            instances = [{
                "prompt": prompt,
                "negativePrompt": negative_prompt or "",
                "sampleCount": 1,
                "aspectRatio": "9:16",  # TikTok 格式
                "safetySetting": "block_some",
                "personGeneration": "allow_adult"
            }]
            
            # 如果有参考图片，添加到实例中
            if image_base64:
                instances[0]["referenceImage"] = {
                    "bytesBase64Encoded": image_base64
                }
            
            # 调用预测
            response = endpoint.predict(instances=instances)
            
            # 解析响应
            if response.predictions:
                # 提取生成的图片（base64编码）
                generated_image_b64 = response.predictions[0].get("bytesBase64Encoded", "")
                image_bytes = base64.b64decode(generated_image_b64)
                
                logger.info("Imagen 3 image generated successfully")
                return image_bytes
            else:
                raise Exception("No predictions returned from Imagen API")
        
        except Exception as e:
            logger.error(f"Imagen API call failed: {e}")
            # 生产环境中可以添加重试逻辑
            raise
    
    async def generate_simple_tryon(
        self,
        product_image: bytes,
        product_type: str = "clothing"
    ) -> bytes:
        """
        简化版：生成单张试穿图
        
        Args:
            product_image: 产品图片
            product_type: 产品类型
        
        Returns:
            单张模特试穿图
        """
        images = await self.generate_tryon_images(
            product_image=product_image,
            product_type=product_type,
            num_images=1,
            pose_variations=False
        )
        return images[0] if images else None


# 全局实例
tryon_service = VirtualTryonService()

