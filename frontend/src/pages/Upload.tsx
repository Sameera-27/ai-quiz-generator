import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  FileText, 
  Trash2, 
  CheckCircle2, 
  AlertCircle, 
  Settings, 
  RefreshCw 
} from 'lucide-react';
import { apiService } from '../services/api';
import type { Document } from '../types';
import FileUploader from '../components/FileUploader';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';

export const Upload: React.FC = () => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const loadDocuments = async () => {
    try {
      setIsLoading(true);
      const docs = await apiService.getDocuments();
      setDocuments(docs);
    } catch (err) {
      console.error(err);
      setError('Failed to fetch documents.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadDocuments();
  }, []);

  const handleUploadSubmit = async (file: File) => {
    // Call our isolated apiService upload function
    await apiService.uploadDocument(file);
    // Reload the documents table to reflect status changes
    const updatedDocs = await apiService.getDocuments();
    setDocuments(updatedDocs);
  };

  const handleDelete = async (id: string) => {
    if (window.confirm('Are you sure you want to delete this document?')) {
      try {
        await apiService.deleteDocument(id);
        setDocuments(documents.filter((d) => d.id !== id));
      } catch (err) {
        console.error(err);
        alert('Failed to delete document.');
      }
    }
  };

  const handleGenerateQuiz = (docId: string) => {
    navigate(`/quiz/config?doc=${docId}`);
  };

  const getStatusBadge = (status: Document['status']) => {
    switch (status) {
      case 'ready':
        return (
          <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-100">
            <CheckCircle2 size={12} />
            <span>Ready</span>
          </span>
        );
      case 'processing':
        return (
          <span className="inline-flex items-center gap-1 text-xs font-bold text-brand-600 bg-brand-50 px-2 py-0.5 rounded-full border border-brand-100">
            <RefreshCw size={12} className="animate-spin" />
            <span>Analyzing</span>
          </span>
        );
      case 'error':
        return (
          <span className="inline-flex items-center gap-1 text-xs font-bold text-red-600 bg-red-50 px-2 py-0.5 rounded-full border border-red-100">
            <AlertCircle size={12} />
            <span>Failed</span>
          </span>
        );
    }
  };

  if (isLoading) {
    return <LoadingSpinner size="lg" message="Loading your document workspace..." />;
  }

  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h1 className="text-3xl font-black text-slate-800 tracking-tight font-display mb-1 flex items-center gap-2">
          Upload Material
        </h1>
        <p className="text-sm text-slate-500 font-medium">
          Add textbook sections, notes, articles, or PDF syllabus guides to extract questions.
        </p>
      </div>

      {error && <ErrorMessage message={error} onRetry={loadDocuments} />}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Upload Zone */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white border border-slate-100 rounded-3xl p-6 md:p-8 shadow-sm space-y-6">
            <h2 className="text-xl font-bold text-slate-800 font-display">New Document</h2>
            <FileUploader onUpload={handleUploadSubmit} />
          </div>
        </div>

        {/* Uploaded Documents List */}
        <div className="space-y-6">
          <h2 className="text-xl font-bold text-slate-800 font-display flex items-center justify-between">
            <span>Recent Uploads</span>
            <span className="text-xs bg-slate-100 text-slate-500 font-bold px-2 py-0.5 rounded-full">
              {documents.length} Files
            </span>
          </h2>

          <div className="space-y-4">
            {documents.map((doc) => (
              <div
                key={doc.id}
                className="bg-white border border-slate-100 rounded-2xl p-4 shadow-sm flex flex-col justify-between gap-4"
              >
                <div className="flex items-start gap-3">
                  <div className="p-2.5 bg-slate-50 text-slate-400 rounded-xl shrink-0">
                    <FileText size={20} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-bold text-slate-800 truncate" title={doc.name}>
                      {doc.name}
                    </p>
                    <p className="text-[10px] text-slate-400 font-medium mt-0.5">
                      {(doc.sizeBytes / 1024 / 1024).toFixed(2)} MB • {new Date(doc.uploadedAt).toLocaleDateString()}
                    </p>
                  </div>
                </div>

                <div className="flex items-center justify-between pt-2 border-t border-slate-50">
                  {getStatusBadge(doc.status)}
                  
                  <div className="flex items-center gap-1">
                    {doc.status === 'ready' && (
                      <button
                        type="button"
                        onClick={() => handleGenerateQuiz(doc.id)}
                        className="p-1.5 text-brand-500 hover:bg-brand-50 rounded-lg transition-colors cursor-pointer"
                        title="Configure Quiz"
                      >
                        <Settings size={16} />
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => handleDelete(doc.id)}
                      className="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors cursor-pointer"
                      title="Delete document"
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                </div>

                {doc.status === 'error' && doc.errorMessage && (
                  <p className="text-[10px] text-red-500 mt-1 font-semibold leading-normal">
                    * {doc.errorMessage}
                  </p>
                )}
              </div>
            ))}

            {documents.length === 0 && (
              <div className="text-center p-8 bg-slate-50 rounded-2xl text-slate-400 text-xs">
                No uploads yet. Use the upload panel to insert study contents.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Upload;
