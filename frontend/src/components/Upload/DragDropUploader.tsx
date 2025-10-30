/**
 * 拖拽上传组件
 */
import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, X, Image as ImageIcon } from 'lucide-react';

interface DragDropUploaderProps {
  onFileSelect: (file: File) => void;
  accept?: Record<string, string[]>;
  maxSize?: number;
}

export const DragDropUploader: React.FC<DragDropUploaderProps> = ({
  onFileSelect,
  accept = { 'image/*': ['.jpeg', '.jpg', '.png'] },
  maxSize = 10 * 1024 * 1024, // 10MB
}) => {
  const [preview, setPreview] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        const file = acceptedFiles[0];
        setSelectedFile(file);
        
        // 生成预览
        const reader = new FileReader();
        reader.onloadend = () => {
          setPreview(reader.result as string);
        };
        reader.readAsDataURL(file);
        
        onFileSelect(file);
      }
    },
    [onFileSelect]
  );

  const { getRootProps, getInputProps, isDragActive, fileRejections } = useDropzone({
    onDrop,
    accept,
    maxSize,
    multiple: false,
  });

  const clearSelection = () => {
    setPreview(null);
    setSelectedFile(null);
  };

  return (
    <div className="w-full">
      {!preview ? (
        <div
          {...getRootProps()}
          className={`
            border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
            transition-colors duration-200
            ${isDragActive 
              ? 'border-primary-500 bg-primary-50' 
              : 'border-gray-300 hover:border-primary-400 bg-gray-50'
            }
          `}
        >
          <input {...getInputProps()} />
          <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
          
          {isDragActive ? (
            <p className="text-lg text-primary-600 font-medium">释放以上传图片...</p>
          ) : (
            <>
              <p className="text-lg text-gray-700 font-medium mb-2">
                拖拽图片到此处，或点击选择
              </p>
              <p className="text-sm text-gray-500">
                支持 JPG、PNG 格式，最大 10MB
              </p>
            </>
          )}
        </div>
      ) : (
        <div className="relative">
          <div className="border-2 border-gray-200 rounded-lg overflow-hidden">
            <img 
              src={preview} 
              alt="预览" 
              className="w-full h-auto object-contain max-h-96"
            />
          </div>
          
          <button
            onClick={clearSelection}
            className="absolute top-2 right-2 p-2 bg-white rounded-full shadow-lg hover:bg-gray-100 transition-colors"
          >
            <X className="h-5 w-5 text-gray-600" />
          </button>
          
          {selectedFile && (
            <div className="mt-3 flex items-center text-sm text-gray-600">
              <ImageIcon className="h-4 w-4 mr-2" />
              <span>{selectedFile.name}</span>
              <span className="ml-2 text-gray-400">
                ({(selectedFile.size / 1024 / 1024).toFixed(2)} MB)
              </span>
            </div>
          )}
        </div>
      )}
      
      {fileRejections.length > 0 && (
        <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-sm text-red-600">
            {fileRejections[0].errors[0].message}
          </p>
        </div>
      )}
    </div>
  );
};

