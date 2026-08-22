import React, { useState, useRef } from 'react';
import { Upload, File, AlertCircle, CheckCircle2 } from 'lucide-react';
import Button from './Button';

interface FileUploaderProps {
  onUpload: (file: File) => Promise<void>;
  allowedExtensions?: string[];
  maxSizeBytes?: number;
}

export const FileUploader: React.FC<FileUploaderProps> = ({
  onUpload,
  allowedExtensions = ['pdf', 'docx', 'txt'],
  maxSizeBytes = 10 * 1024 * 1024, // 10MB default
}) => {
  const [isDragActive, setIsDragActive] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<'idle' | 'uploading' | 'success' | 'error'>('idle');
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  const validateFile = (selectedFile: File): boolean => {
    setError(null);
    const extension = selectedFile.name.split('.').pop()?.toLowerCase();
    
    if (!extension || !allowedExtensions.includes(extension)) {
      setError(`Invalid file format. Supported formats: ${allowedExtensions.map(e => e.toUpperCase()).join(', ')}.`);
      setStatus('error');
      return false;
    }

    if (selectedFile.size > maxSizeBytes) {
      const maxSizeMB = (maxSizeBytes / (1024 * 1024)).toFixed(0);
      setError(`File is too large. Maximum allowed size is ${maxSizeMB}MB.`);
      setStatus('error');
      return false;
    }

    return true;
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setIsDragActive(true);
    } else if (e.type === 'dragleave') {
      setIsDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0];
      if (validateFile(droppedFile)) {
        setFile(droppedFile);
        setStatus('idle');
      }
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      if (validateFile(selectedFile)) {
        setFile(selectedFile);
        setStatus('idle');
      }
    }
  };

  const onButtonClick = () => {
    fileInputRef.current?.click();
  };

  const handleUploadSubmit = async () => {
    if (!file) return;
    try {
      setStatus('uploading');
      await onUpload(file);
      setStatus('success');
    } catch (err: unknown) {
      setStatus('error');
      if (err instanceof Error) {
        setError(err.message || 'Failed to process document.');
      } else {
        setError('Failed to process document.');
      }
    }
  };

  const handleReset = () => {
    setFile(null);
    setError(null);
    setStatus('idle');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const formatBytes = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const dm = 2;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
  };

  return (
    <div className="w-full max-w-2xl mx-auto space-y-4">
      <div
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        className={`w-full p-8 md:p-12 border-2 border-dashed rounded-3xl text-center transition-all duration-200 ${
          isDragActive
            ? 'border-brand-500 bg-brand-50/20'
            : file
            ? 'border-emerald-300 bg-emerald-50/10'
            : 'border-slate-200 hover:border-brand-300 bg-white'
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          className="hidden"
          accept={allowedExtensions.map(ext => `.${ext}`).join(',')}
          onChange={handleChange}
          disabled={status === 'uploading'}
        />

        <div className="flex flex-col items-center justify-center space-y-4">
          {!file && (
            <>
              <div className="p-4 bg-brand-50 text-brand-500 rounded-full">
                <Upload size={32} />
              </div>
              <div>
                <p className="text-base font-bold text-slate-700 font-display">
                  Drag and drop your study document here
                </p>
                <p className="text-sm text-slate-400 mt-1 font-sans">
                  Supports PDF, DOCX, TXT up to 10MB
                </p>
              </div>
              <Button
                variant="outline"
                size="sm"
                onClick={onButtonClick}
                disabled={status === 'uploading'}
              >
                Browse Files
              </Button>
            </>
          )}

          {file && (
            <>
              <div className={`p-4 rounded-full ${status === 'success' ? 'bg-emerald-50 text-emerald-500' : 'bg-brand-50 text-brand-500'}`}>
                {status === 'success' ? <CheckCircle2 size={32} /> : <File size={32} />}
              </div>
              <div>
                <p className="text-base font-bold text-slate-700 font-display truncate max-w-md">
                  {file.name}
                </p>
                <p className="text-sm text-slate-400 mt-1">
                  Size: {formatBytes(file.size)}
                </p>
              </div>
              
              {status === 'idle' && (
                <div className="flex items-center gap-3">
                  <Button variant="primary" onClick={handleUploadSubmit}>
                    Generate Quiz Material
                  </Button>
                  <Button variant="ghost" size="sm" onClick={handleReset}>
                    Remove
                  </Button>
                </div>
              )}

              {status === 'uploading' && (
                <div className="space-y-2 w-full max-w-xs">
                  <div className="flex justify-center items-center gap-2 text-brand-500 text-sm font-semibold">
                    <span className="animate-spin rounded-full h-4 w-4 border-2 border-brand-100 border-t-brand-500" />
                    <span>Analyzing & extracting text...</span>
                  </div>
                </div>
              )}

              {status === 'success' && (
                <div className="space-y-3">
                  <p className="text-sm text-emerald-600 font-semibold">
                    Document processed successfully!
                  </p>
                  <Button variant="secondary" size="sm" onClick={handleReset}>
                    Upload Another
                  </Button>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {status === 'error' && error && (
        <div className="p-4 bg-red-50 border border-red-100 rounded-2xl flex items-start gap-3 text-red-800">
          <AlertCircle size={20} className="shrink-0 text-red-500 mt-0.5" />
          <div className="flex-1 text-sm text-left">
            <span className="font-bold">Upload Error: </span>
            {error}
          </div>
          <button type="button" onClick={handleReset} className="text-xs font-bold text-red-600 hover:text-red-800 uppercase">
            Dismiss
          </button>
        </div>
      )}
    </div>
  );
};

export default FileUploader;
