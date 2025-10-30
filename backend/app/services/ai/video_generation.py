"""
视频生成服务
支持 OpenAI Sora 和 Google Veo 3.1
"""
from typing import Optional, Dict
import httpx
import asyncio
from loguru import logger
import base64

from openai import AsyncOpenAI

from app.core.config import settings
from app.services.ai.prompt_builder import prompt_builder


class VideoGenerationService:
    """视频生成服务"""
    
    def __init__(self):
        """初始化 AI 客户端"""
        # OpenAI Sora
        if settings.OPENAI_API_KEY:
            self.openai_client = AsyncOpenAI(
                api_key=settings.OPENAI_API_KEY,
                organization=settings.OPENAI_ORG_ID
            )
            logger.info("OpenAI client initialized for Sora")
        else:
            self.openai_client = None
            logger.warning("OPENAI_API_KEY not set, Sora unavailable")
        
        # Google Veo (备选)
        self.veo_available = bool(settings.GOOGLE_CLOUD_PROJECT)
        if self.veo_available:
            logger.info("Google Veo available as fallback")
    
    async def generate_video(
        self,
        image: bytes,
        template: Dict,
        duration: int = 15,
        prefer_sora: bool = True
    ) -> bytes:
        """
        生成视频
        
        Args:
            image: 输入图片（模特试穿图）
            template: 运镜模板配置
            duration: 视频时长（秒）
            prefer_sora: 优先使用 Sora
        
        Returns:
            生成的视频数据（MP4格式）
        """
        # 构建提示词
        template_name = template.get('name', 'zoom_in_smooth')
        prompts = prompt_builder.build_video_prompt(template_name, duration)
        
        try:
            if prefer_sora and self.openai_client:
                logger.info("Attempting video generation with Sora")
                return await self._generate_with_sora(
                    image=image,
                    prompt=prompts['prompt'],
                    duration=duration
                )
            elif self.veo_available:
                logger.info("Attempting video generation with Veo")
                return await self._generate_with_veo(
                    image=image,
                    prompt=prompts['prompt'],
                    duration=duration
                )
            else:
                raise Exception("No video generation service available")
        
        except Exception as e:
            logger.error(f"Primary video generation failed: {e}")
            
            # 降级处理
            if prefer_sora and self.veo_available:
                logger.info("Falling back to Veo")
                try:
                    return await self._generate_with_veo(
                        image=image,
                        prompt=prompts['prompt'],
                        duration=duration
                    )
                except Exception as veo_error:
                    logger.error(f"Veo fallback also failed: {veo_error}")
            
            raise Exception(f"Video generation failed: {e}")
    
    async def _generate_with_sora(
        self,
        image: bytes,
        prompt: str,
        duration: int = 15
    ) -> bytes:
        """
        使用 OpenAI Sora 生成视频
        
        Args:
            image: 输入图片
            prompt: 提示词
            duration: 时长
        
        Returns:
            视频数据
        """
        try:
            # 优化 Prompt
            enhanced_prompt = prompt_builder.enhance_prompt_for_sora(prompt)
            
            # 编码图片为 base64
            image_base64 = base64.b64encode(image).decode('utf-8')
            
            # 调用 Sora API
            # 注意：以下是示例代码，实际 Sora API 可能有不同接口
            # 需要根据 OpenAI 最新文档调整
            
            response = await self.openai_client.videos.generate(
                model="sora-1.0",  # 模型名称可能会变化
                prompt=enhanced_prompt,
                image=image_base64,
                duration=duration,
                size="1080x1920",  # 9:16 竖屏
                quality="high",
                format="mp4"
            )
            
            # 获取视频URL或数据
            if hasattr(response, 'data'):
                video_bytes = response.data
            elif hasattr(response, 'url'):
                # 如果返回URL，需要下载
                async with httpx.AsyncClient() as client:
                    video_response = await client.get(response.url)
                    video_bytes = video_response.content
            else:
                raise Exception("Unexpected Sora API response format")
            
            logger.info(f"Sora video generated successfully ({len(video_bytes)} bytes)")
            return video_bytes
        
        except Exception as e:
            logger.error(f"Sora generation failed: {e}")
            raise
    
    async def _generate_with_veo(
        self,
        image: bytes,
        prompt: str,
        duration: int = 15
    ) -> bytes:
        """
        使用 Google Veo 3.1 生成视频
        
        Args:
            image: 输入图片
            prompt: 提示词
            duration: 时长
        
        Returns:
            视频数据
        """
        try:
            # 优化 Prompt
            enhanced_prompt = prompt_builder.enhance_prompt_for_veo(prompt)
            
            # 编码图片
            image_base64 = base64.b64encode(image).decode('utf-8')
            
            # 调用 Veo API
            # 注意：以下是示例代码，实际 Veo API 接口需要根据 Google Cloud 文档调整
            
            endpoint = f"https://us-central1-aiplatform.googleapis.com/v1/projects/{settings.GOOGLE_CLOUD_PROJECT}/locations/us-central1/publishers/google/models/veo-3.1:predict"
            
            headers = {
                "Authorization": f"Bearer {await self._get_gcp_token()}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "instances": [{
                    "prompt": enhanced_prompt,
                    "image": {
                        "bytesBase64Encoded": image_base64
                    },
                    "parameters": {
                        "duration": duration,
                        "aspectRatio": "9:16",
                        "resolution": "1080x1920",
                        "outputFormat": "mp4"
                    }
                }]
            }
            
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(endpoint, json=payload, headers=headers)
                
                if response.status_code == 200:
                    result = response.json()
                    # 解析视频数据
                    if 'predictions' in result and len(result['predictions']) > 0:
                        video_b64 = result['predictions'][0].get('videoBase64', '')
                        video_bytes = base64.b64decode(video_b64)
                        
                        logger.info(f"Veo video generated successfully ({len(video_bytes)} bytes)")
                        return video_bytes
                    else:
                        raise Exception("No predictions in Veo response")
                else:
                    raise Exception(f"Veo API error: {response.status_code} - {response.text}")
        
        except Exception as e:
            logger.error(f"Veo generation failed: {e}")
            raise
    
    async def _get_gcp_token(self) -> str:
        """获取 GCP 访问令牌"""
        from google.auth.transport.requests import Request
        from google.oauth2 import service_account
        
        credentials = service_account.Credentials.from_service_account_file(
            settings.GOOGLE_APPLICATION_CREDENTIALS,
            scopes=['https://www.googleapis.com/auth/cloud-platform']
        )
        
        credentials.refresh(Request())
        return credentials.token
    
    async def check_generation_status(self, job_id: str) -> Dict:
        """
        检查异步生成任务状态（如果API支持）
        
        Args:
            job_id: 任务ID
        
        Returns:
            状态信息
        """
        # 这取决于具体API是否支持异步生成
        # 示例实现
        return {
            "job_id": job_id,
            "status": "completed",
            "progress": 100
        }


# 全局实例
video_gen_service = VideoGenerationService()

