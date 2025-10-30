/**
 * 模板选择器组件
 */
import React, { useEffect, useState } from 'react';
import { api } from '@/services/api';
import { Camera, CheckCircle } from 'lucide-react';

interface Template {
  id: string;
  name: string;
  display_name: string;
  description: string;
  category: string;
  thumbnail_url?: string;
  usage_count: number;
}

interface TemplateSelectorProps {
  onSelect: (templateId: string) => void;
  selectedId?: string;
}

export const TemplateSelector: React.FC<TemplateSelectorProps> = ({
  onSelect,
  selectedId,
}) => {
  const [templates, setTemplates] = useState<Template[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadTemplates();
  }, []);

  const loadTemplates = async () => {
    try {
      setLoading(true);
      const data = await api.getTemplates();
      setTemplates(data);
    } catch (err) {
      setError('加载模板失败');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-12 text-red-600">
        <p>{error}</p>
        <button
          onClick={loadTemplates}
          className="mt-4 text-primary-600 hover:underline"
        >
          重试
        </button>
      </div>
    );
  }

  return (
    <div>
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        选择运镜风格
      </h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {templates.map((template) => (
          <div
            key={template.id}
            onClick={() => onSelect(template.id)}
            className={`
              relative border-2 rounded-lg p-4 cursor-pointer transition-all
              ${selectedId === template.id
                ? 'border-primary-500 bg-primary-50 shadow-md'
                : 'border-gray-200 hover:border-primary-300 hover:shadow'
              }
            `}
          >
            {selectedId === template.id && (
              <CheckCircle className="absolute top-2 right-2 h-6 w-6 text-primary-600" />
            )}
            
            <div className="flex items-start mb-2">
              <Camera className="h-5 w-5 text-gray-500 mr-2 mt-0.5" />
              <div className="flex-1">
                <h4 className="font-medium text-gray-900">
                  {template.display_name}
                </h4>
                <p className="text-sm text-gray-500 mt-1">
                  {template.description}
                </p>
              </div>
            </div>
            
            <div className="mt-3 flex items-center text-xs text-gray-400">
              <span>已使用 {template.usage_count} 次</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

