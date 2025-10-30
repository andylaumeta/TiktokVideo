"""
视频处理工具
使用 FFmpeg 进行后期处理
"""
import subprocess
import os
from typing import Optional
from pathlib import Path
from loguru import logger
import tempfile


class VideoProcessor:
    """视频处理器"""
    
    @staticmethod
    def enhance_video(
        input_path: str,
        output_path: str,
        saturation: float = 1.2,
        contrast: float = 1.1,
        brightness: float = 0.0,
        codec: str = "libx264",
        crf: int = 23,
        preset: str = "medium"
    ) -> bool:
        """
        增强视频质量
        
        Args:
            input_path: 输入视频路径
            output_path: 输出视频路径
            saturation: 饱和度增益 (1.0 = 原始)
            contrast: 对比度增益 (1.0 = 原始)
            brightness: 亮度调整 (0.0 = 原始)
            codec: 视频编码器
            crf: 质量参数 (18-28，越小质量越高)
            preset: 编码速度预设
        
        Returns:
            是否成功
        """
        try:
            # 构建 FFmpeg 命令
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-vf', f'eq=saturation={saturation}:contrast={contrast}:brightness={brightness}',
                '-c:v', codec,
                '-preset', preset,
                '-crf', str(crf),
                '-pix_fmt', 'yuv420p',  # 兼容性
                '-movflags', '+faststart',  # 优化网络播放
                '-y',  # 覆盖输出文件
                output_path
            ]
            
            logger.debug(f"Running FFmpeg command: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            if result.returncode == 0:
                logger.info(f"Video enhanced successfully: {output_path}")
                return True
            else:
                logger.error(f"FFmpeg error: {result.stderr}")
                return False
        
        except subprocess.TimeoutExpired:
            logger.error("FFmpeg processing timeout")
            return False
        except Exception as e:
            logger.error(f"Video enhancement failed: {e}")
            return False
    
    @staticmethod
    def add_watermark(
        input_path: str,
        output_path: str,
        watermark_text: str = "",
        position: str = "bottom_right"
    ) -> bool:
        """
        添加水印
        
        Args:
            input_path: 输入视频
            output_path: 输出视频
            watermark_text: 水印文字
            position: 位置 (top_left, top_right, bottom_left, bottom_right, center)
        
        Returns:
            是否成功
        """
        try:
            # 位置映射
            position_map = {
                "top_left": "10:10",
                "top_right": "w-tw-10:10",
                "bottom_left": "10:h-th-10",
                "bottom_right": "w-tw-10:h-th-10",
                "center": "(w-tw)/2:(h-th)/2"
            }
            
            pos = position_map.get(position, "w-tw-10:h-th-10")
            
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-vf', f"drawtext=text='{watermark_text}':fontcolor=white:fontsize=24:x={pos}",
                '-codec:a', 'copy',
                '-y',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, timeout=300)
            
            if result.returncode == 0:
                logger.info("Watermark added successfully")
                return True
            else:
                logger.error(f"Watermark addition failed: {result.stderr.decode()}")
                return False
        
        except Exception as e:
            logger.error(f"Watermark processing failed: {e}")
            return False
    
    @staticmethod
    def generate_thumbnail(
        video_path: str,
        output_path: str,
        time_position: str = "00:00:02"
    ) -> bool:
        """
        生成视频缩略图
        
        Args:
            video_path: 视频路径
            output_path: 缩略图输出路径
            time_position: 截取时间点
        
        Returns:
            是否成功
        """
        try:
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-ss', time_position,
                '-vframes', '1',
                '-vf', 'scale=270:480',  # 9:16 缩略图
                '-y',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, timeout=30)
            
            if result.returncode == 0:
                logger.info(f"Thumbnail generated: {output_path}")
                return True
            else:
                logger.error(f"Thumbnail generation failed")
                return False
        
        except Exception as e:
            logger.error(f"Thumbnail processing failed: {e}")
            return False
    
    @staticmethod
    def get_video_info(video_path: str) -> dict:
        """
        获取视频信息
        
        Args:
            video_path: 视频路径
        
        Returns:
            包含时长、分辨率等信息的字典
        """
        try:
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                import json
                data = json.loads(result.stdout)
                
                # 提取视频流信息
                video_stream = next(
                    (s for s in data.get('streams', []) if s['codec_type'] == 'video'),
                    {}
                )
                
                return {
                    'duration': float(data.get('format', {}).get('duration', 0)),
                    'size': int(data.get('format', {}).get('size', 0)),
                    'width': video_stream.get('width', 0),
                    'height': video_stream.get('height', 0),
                    'codec': video_stream.get('codec_name', ''),
                    'fps': eval(video_stream.get('r_frame_rate', '0/1'))
                }
            else:
                logger.error("Failed to get video info")
                return {}
        
        except Exception as e:
            logger.error(f"Get video info failed: {e}")
            return {}
    
    @staticmethod
    def convert_to_tiktok_format(input_path: str, output_path: str) -> bool:
        """
        转换为 TikTok 标准格式
        
        Args:
            input_path: 输入视频
            output_path: 输出视频
        
        Returns:
            是否成功
        """
        try:
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-vf', 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2',
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-pix_fmt', 'yuv420p',
                '-r', '30',  # 30 FPS
                '-movflags', '+faststart',
                '-y',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, timeout=300)
            
            if result.returncode == 0:
                logger.info("Video converted to TikTok format")
                return True
            else:
                logger.error(f"Format conversion failed")
                return False
        
        except Exception as e:
            logger.error(f"Format conversion failed: {e}")
            return False


# 全局实例
video_processor = VideoProcessor()

