"""
AI Prompt 构建器
为不同的AI服务构建优化的提示词
"""
from typing import Dict, List, Optional
from loguru import logger


class PromptBuilder:
    """AI提示词构建器"""
    
    # ==================== 虚拟试穿 Prompts ====================
    
    TRYON_BASE_TEMPLATE = """
Professional fashion model wearing {product_description}, 
{pose} pose, {lighting} lighting, 
high-end fashion photography style,
clean background, ultra-high quality, 4K resolution
"""
    
    TRYON_CLOTHING_TEMPLATE = """
Professional {ethnicity} fashion model wearing the clothing item shown in the reference image,
{pose} pose with confident expression,
studio lighting with soft shadows,
clean white background,
high-end fashion photography aesthetic,
realistic fabric texture and draping,
sharp focus, 4K quality
"""
    
    TRYON_SHOES_TEMPLATE = """
Professional {ethnicity} model wearing the shoes from the reference image,
full body shot showing the shoes prominently,
{pose} pose,
studio lighting,
clean background,
fashion photography style,
realistic material rendering,
4K quality
"""
    
    # ==================== 视频生成 Prompts ====================
    
    VIDEO_PROMPTS = {
        "zoom_in_smooth": {
            "prompt": "Slow smooth camera push-in movement from full body to medium shot, professional fashion model showcasing the outfit, cinematic lighting with soft shadows, TikTok trending aesthetic, dynamic yet elegant, {duration} seconds duration, 9:16 vertical format",
            "negative_prompt": "blurry, distorted, low quality, shaky camera, harsh shadows"
        },
        "rotate_360": {
            "prompt": "Smooth 360-degree camera rotation around the fashion model, showcasing all angles of the outfit, professional studio lighting, modern TikTok style, fluid circular motion, {duration} seconds duration, 9:16 vertical format",
            "negative_prompt": "jerky movement, blurry, low quality, uneven rotation, distorted proportions"
        },
        "pan_up_vertical": {
            "prompt": "Vertical camera pan from shoes to face, smooth upward movement revealing the full outfit, trendy TikTok fashion aesthetic, dynamic lighting, professional model pose, {duration} seconds duration, 9:16 vertical format",
            "negative_prompt": "shaky, blurry, uneven panning, low quality, distorted"
        },
        "dynamic_blur": {
            "prompt": "Dynamic camera zoom with cinematic depth of field blur effect, professional fashion showcase, modern and stylish TikTok aesthetic, smooth focus transitions, artistic blur background, {duration} seconds duration, 9:16 vertical format",
            "negative_prompt": "over-blurred, motion sickness inducing, low quality, distracting blur"
        },
        "multi_angle_combo": {
            "prompt": "Multiple camera angle showcase with smooth transitions, showing front, side, back and detail shots of the outfit, energetic TikTok editing style, professional fashion presentation, quick cuts between angles, {duration} seconds total duration, 9:16 vertical format",
            "negative_prompt": "jarring cuts, inconsistent lighting, low quality, disorienting transitions"
        }
    }
    
    # ==================== 姿势选项 ====================
    
    POSES = {
        "confident": "confident standing",
        "walking": "casual walking",
        "turning": "elegant turning",
        "seated": "stylishly seated",
        "dynamic": "dynamic movement"
    }
    
    # ==================== 灯光选项 ====================
    
    LIGHTING = {
        "studio": "professional studio",
        "natural": "soft natural",
        "dramatic": "dramatic high-contrast",
        "soft": "soft diffused"
    }
    
    # ==================== 人种选项 ====================
    
    ETHNICITIES = [
        "Asian",
        "Caucasian",
        "African",
        "Latino",
        "Middle Eastern",
        "Mixed race"
    ]
    
    def build_tryon_prompt(
        self,
        product_type: str = "clothing",
        ethnicity: str = "Asian",
        pose: str = "confident",
        lighting: str = "studio",
        additional_details: Optional[str] = None
    ) -> str:
        """
        构建虚拟试穿提示词
        
        Args:
            product_type: 产品类型 ('clothing' 或 'shoes')
            ethnicity: 模特人种
            pose: 姿势类型
            lighting: 灯光类型
            additional_details: 额外细节
        
        Returns:
            完整的提示词
        """
        # 选择对应模板
        if product_type == "shoes":
            template = self.TRYON_SHOES_TEMPLATE
        else:
            template = self.TRYON_CLOTHING_TEMPLATE
        
        # 构建提示词
        prompt = template.format(
            ethnicity=ethnicity,
            pose=self.POSES.get(pose, "confident standing"),
            lighting=self.LIGHTING.get(lighting, "professional studio")
        )
        
        # 添加额外细节
        if additional_details:
            prompt += f"\n{additional_details}"
        
        logger.debug(f"Built tryon prompt for {product_type}: {prompt[:100]}...")
        return prompt.strip()
    
    def build_video_prompt(
        self,
        template_name: str,
        duration: int = 15,
        additional_instructions: Optional[str] = None
    ) -> Dict[str, str]:
        """
        构建视频生成提示词
        
        Args:
            template_name: 模板名称（如 'zoom_in_smooth'）
            duration: 视频时长（秒）
            additional_instructions: 额外指令
        
        Returns:
            包含 prompt 和 negative_prompt 的字典
        """
        if template_name not in self.VIDEO_PROMPTS:
            logger.warning(f"Template {template_name} not found, using default")
            template_name = "zoom_in_smooth"
        
        template = self.VIDEO_PROMPTS[template_name]
        
        # 格式化提示词
        prompt = template["prompt"].format(duration=duration)
        
        # 添加额外指令
        if additional_instructions:
            prompt += f" {additional_instructions}"
        
        result = {
            "prompt": prompt.strip(),
            "negative_prompt": template["negative_prompt"]
        }
        
        logger.debug(f"Built video prompt for {template_name}")
        return result
    
    def enhance_prompt_for_sora(self, base_prompt: str) -> str:
        """
        为 OpenAI Sora 优化提示词
        
        Args:
            base_prompt: 基础提示词
        
        Returns:
            优化后的提示词
        """
        # Sora 特定优化
        enhancements = [
            "cinematic quality",
            "smooth camera movement",
            "professional lighting",
            "high resolution 1080x1920"
        ]
        
        enhanced = f"{base_prompt}, " + ", ".join(enhancements)
        return enhanced
    
    def enhance_prompt_for_veo(self, base_prompt: str) -> str:
        """
        为 Google Veo 优化提示词
        
        Args:
            base_prompt: 基础提示词
        
        Returns:
            优化后的提示词
        """
        # Veo 特定优化
        enhancements = [
            "photorealistic",
            "consistent motion",
            "temporal coherence",
            "9:16 aspect ratio"
        ]
        
        enhanced = f"{base_prompt}, " + ", ".join(enhancements)
        return enhanced
    
    @staticmethod
    def extract_product_description(metadata: Dict) -> str:
        """
        从元数据提取产品描述
        
        Args:
            metadata: 产品元数据（如颜色、类型等）
        
        Returns:
            产品描述字符串
        """
        description_parts = []
        
        if 'color' in metadata:
            description_parts.append(metadata['color'])
        
        if 'style' in metadata:
            description_parts.append(metadata['style'])
        
        if 'product_type' in metadata:
            description_parts.append(metadata['product_type'])
        
        return " ".join(description_parts) if description_parts else "fashionable outfit"


# 全局实例
prompt_builder = PromptBuilder()

