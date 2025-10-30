/**
 * 视频播放器组件
 */
import React from 'react';
import { Download, Share2 } from 'lucide-react';
import { api } from '@/services/api';

interface VideoPlayerProps {
  videoUrl: string;
  thumbnailUrl?: string;
  videoId: string;
}

export const VideoPlayer: React.FC<VideoPlayerProps> = ({
  videoUrl,
  thumbnailUrl,
  videoId,
}) => {
  const handleDownload = async () => {
    try {
      // 记录下载
      await api.trackDownload(videoId);
      
      // 触发下载
      const link = document.createElement('a');
      link.href = videoUrl;
      link.download = `tiktok_video_${videoId}.mp4`;
      link.click();
    } catch (error) {
      console.error('Download failed:', error);
      alert('下载失败，请重试');
    }
  };

  const handleShare = async () => {
    try {
      if (navigator.share) {
        await navigator.share({
          title: 'TikTok 视频',
          text: '看看我用 AI 生成的视频！',
          url: videoUrl,
        });
      } else {
        // 复制链接到剪贴板
        await navigator.clipboard.writeText(videoUrl);
        alert('链接已复制到剪贴板');
      }
    } catch (error) {
      console.error('Share failed:', error);
    }
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg overflow-hidden">
      <div className="aspect-[9/16] bg-black flex items-center justify-center max-h-[600px]">
        <video
          controls
          className="w-full h-full"
          poster={thumbnailUrl}
          preload="metadata"
        >
          <source src={videoUrl} type="video/mp4" />
          您的浏览器不支持视频播放
        </video>
      </div>
      
      <div className="p-4 flex gap-2">
        <button
          onClick={handleDownload}
          className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          <Download className="h-4 w-4" />
          <span>下载视频</span>
        </button>
        
        <button
          onClick={handleShare}
          className="flex items-center justify-center gap-2 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
        >
          <Share2 className="h-4 w-4" />
          <span>分享</span>
        </button>
      </div>
    </div>
  );
};

