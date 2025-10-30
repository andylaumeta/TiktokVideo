/**
 * 视频生成状态组件
 */
import React from 'react';
import { CheckCircle, XCircle, Loader2 } from 'lucide-react';

interface GenerationStatusProps {
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled';
  currentStage: number;
  totalStages: number;
  progressPercentage: number;
  errorMessage?: string;
}

const STAGE_NAMES = [
  '初始化',
  '背景移除',
  '虚拟试穿',
  '视频生成',
  '后期处理',
];

export const GenerationStatus: React.FC<GenerationStatusProps> = ({
  status,
  currentStage,
  totalStages,
  progressPercentage,
  errorMessage,
}) => {
  const getStatusColor = () => {
    switch (status) {
      case 'completed':
        return 'text-green-600';
      case 'failed':
      case 'cancelled':
        return 'text-red-600';
      case 'processing':
        return 'text-primary-600';
      default:
        return 'text-gray-600';
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-6 w-6 text-green-600" />;
      case 'failed':
      case 'cancelled':
        return <XCircle className="h-6 w-6 text-red-600" />;
      case 'processing':
        return <Loader2 className="h-6 w-6 text-primary-600 animate-spin" />;
      default:
        return <Loader2 className="h-6 w-6 text-gray-400" />;
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'completed':
        return '生成完成';
      case 'failed':
        return '生成失败';
      case 'cancelled':
        return '已取消';
      case 'processing':
        return `正在${STAGE_NAMES[currentStage]}...`;
      default:
        return '等待中';
    }
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6">
      <div className="flex items-center mb-4">
        {getStatusIcon()}
        <h3 className={`ml-3 text-lg font-semibold ${getStatusColor()}`}>
          {getStatusText()}
        </h3>
      </div>
      
      {status === 'processing' && (
        <>
          <div className="mb-4">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>进度</span>
              <span>{progressPercentage}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${progressPercentage}%` }}
              />
            </div>
          </div>
          
          <div className="space-y-2">
            {STAGE_NAMES.slice(1).map((name, index) => (
              <div
                key={index}
                className={`flex items-center text-sm ${
                  index + 1 < currentStage
                    ? 'text-green-600'
                    : index + 1 === currentStage
                    ? 'text-primary-600 font-medium'
                    : 'text-gray-400'
                }`}
              >
                <div
                  className={`w-2 h-2 rounded-full mr-2 ${
                    index + 1 < currentStage
                      ? 'bg-green-600'
                      : index + 1 === currentStage
                      ? 'bg-primary-600 animate-pulse'
                      : 'bg-gray-300'
                  }`}
                />
                <span>{name}</span>
              </div>
            ))}
          </div>
        </>
      )}
      
      {status === 'failed' && errorMessage && (
        <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded">
          <p className="text-sm text-red-600">{errorMessage}</p>
        </div>
      )}
      
      {status === 'processing' && (
        <p className="mt-4 text-xs text-gray-500">
          预计需要 3-5 分钟，请耐心等待...
        </p>
      )}
    </div>
  );
};

