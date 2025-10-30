/**
 * 主应用组件
 */
import React, { useState } from 'react';
import { DragDropUploader } from './components/Upload/DragDropUploader';
import { TemplateSelector } from './components/Template/TemplateSelector';
import { GenerationStatus } from './components/Video/GenerationStatus';
import { VideoPlayer } from './components/Video/VideoPlayer';
import { useTaskPolling } from './hooks/useTaskPolling';
import { useAuthProvider, AuthContext } from './hooks/useAuth';
import { api } from './services/api';
import { Film, User, LogOut } from 'lucide-react';

function App() {
  const authValue = useAuthProvider();
  const { user, loading: authLoading, logout } = authValue;

  const [step, setStep] = useState<'upload' | 'template' | 'generating' | 'completed'>('upload');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [selectedTemplate, setSelectedTemplate] = useState<string>('');
  const [currentTaskId, setCurrentTaskId] = useState<string | null>(null);
  const [videoId, setVideoId] = useState<string>('');
  const [videoUrl, setVideoUrl] = useState<string>('');
  const [thumbnailUrl, setThumbnailUrl] = useState<string>('');

  const { taskStatus } = useTaskPolling(currentTaskId);

  // 监听任务状态变化
  React.useEffect(() => {
    if (taskStatus?.status === 'completed') {
      // 获取视频详情
      if (videoId) {
        api.getVideo(videoId).then((video) => {
          setVideoUrl(video.final_video_url);
          setThumbnailUrl(video.thumbnail_url);
          setStep('completed');
        });
      }
    }
  }, [taskStatus, videoId]);

  const handleFileSelect = (file: File) => {
    setSelectedFile(file);
  };

  const handleTemplateSelect = (templateId: string) => {
    setSelectedTemplate(templateId);
  };

  const handleNext = () => {
    if (step === 'upload' && selectedFile) {
      setStep('template');
    } else if (step === 'template' && selectedTemplate) {
      handleStartGeneration();
    }
  };

  const handleStartGeneration = async () => {
    if (!selectedFile || !selectedTemplate) return;

    try {
      setStep('generating');
      
      const response = await api.uploadImage(selectedFile, selectedTemplate, 'clothing');
      
      setCurrentTaskId(response.task_id);
      setVideoId(response.video_id);
    } catch (error) {
      console.error('Upload failed:', error);
      alert('上传失败，请重试');
      setStep('template');
    }
  };

  const handleReset = () => {
    setStep('upload');
    setSelectedFile(null);
    setSelectedTemplate('');
    setCurrentTaskId(null);
    setVideoId('');
    setVideoUrl('');
    setThumbnailUrl('');
  };

  if (authLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (!user) {
    return (
      <AuthContext.Provider value={authValue}>
        <LoginPage />
      </AuthContext.Provider>
    );
  }

  return (
    <AuthContext.Provider value={authValue}>
      <div className="min-h-screen bg-gray-50">
        {/* Header */}
        <header className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-between h-16">
              <div className="flex items-center">
                <Film className="h-8 w-8 text-primary-600" />
                <h1 className="ml-3 text-xl font-bold text-gray-900">
                  TikTok 视频生成器
                </h1>
              </div>
              
              <div className="flex items-center gap-4">
                <div className="flex items-center text-sm text-gray-600">
                  <User className="h-4 w-4 mr-1" />
                  <span>{user.email}</span>
                  <span className="ml-3 px-2 py-1 bg-primary-100 text-primary-700 rounded">
                    {user.credits} 积分
                  </span>
                </div>
                <button
                  onClick={logout}
                  className="flex items-center text-sm text-gray-600 hover:text-gray-900"
                >
                  <LogOut className="h-4 w-4 mr-1" />
                  <span>退出</span>
                </button>
              </div>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Left Column */}
            <div className="space-y-6">
              {step === 'upload' && (
                <div className="bg-white rounded-lg p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-gray-900 mb-4">
                    上传产品图片
                  </h2>
                  <DragDropUploader onFileSelect={handleFileSelect} />
                </div>
              )}

              {(step === 'template' || step === 'generating' || step === 'completed') && (
                <div className="bg-white rounded-lg p-6 shadow-sm">
                  <TemplateSelector
                    onSelect={handleTemplateSelect}
                    selectedId={selectedTemplate}
                  />
                </div>
              )}

              {(step === 'upload' || step === 'template') && (
                <div className="flex gap-3">
                  {step === 'template' && (
                    <button
                      onClick={() => setStep('upload')}
                      className="flex-1 px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
                    >
                      上一步
                    </button>
                  )}
                  <button
                    onClick={handleNext}
                    disabled={
                      (step === 'upload' && !selectedFile) ||
                      (step === 'template' && !selectedTemplate)
                    }
                    className="flex-1 px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed"
                  >
                    {step === 'upload' ? '下一步' : '开始生成'}
                  </button>
                </div>
              )}
            </div>

            {/* Right Column */}
            <div>
              {step === 'generating' && taskStatus && (
                <GenerationStatus
                  status={taskStatus.status}
                  currentStage={taskStatus.current_stage}
                  totalStages={taskStatus.total_stages}
                  progressPercentage={taskStatus.progress_percentage}
                  errorMessage={taskStatus.error_message}
                />
              )}

              {step === 'completed' && videoUrl && (
                <div className="space-y-4">
                  <VideoPlayer
                    videoUrl={videoUrl}
                    thumbnailUrl={thumbnailUrl}
                    videoId={videoId}
                  />
                  <button
                    onClick={handleReset}
                    className="w-full px-6 py-3 border border-primary-600 text-primary-600 rounded-lg hover:bg-primary-50 transition-colors"
                  >
                    生成新视频
                  </button>
                </div>
              )}
            </div>
          </div>
        </main>
      </div>
    </AuthContext.Provider>
  );
}

// 简化的登录页面组件
function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login(email, password);
    } catch (error) {
      alert('登录失败，请检查邮箱和密码');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full bg-white rounded-lg shadow-lg p-8">
        <div className="text-center mb-8">
          <Film className="mx-auto h-12 w-12 text-primary-600" />
          <h2 className="mt-4 text-2xl font-bold text-gray-900">TikTok 视频生成器</h2>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">邮箱</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">密码</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              required
            />
          </div>
          <button
            type="submit"
            className="w-full px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            登录
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;

