import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Sparkles, AlertCircle, FileText, ArrowRight } from 'lucide-react';
import { apiService } from '../services/api';
import type { Document } from '../types';
import LoadingSpinner from '../components/LoadingSpinner';
import Button from '../components/Button';

export const QuizConfig: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialDocId = searchParams.get('doc') || '';

  const [documents, setDocuments] = useState<Document[]>([]);
  const [selectedDocId, setSelectedDocId] = useState(initialDocId);
  const [title, setTitle] = useState('');
  const [questionCount, setQuestionCount] = useState(5);
  const [difficulty, setDifficulty] = useState<'easy' | 'medium' | 'hard' | 'adaptive'>('medium');
  const [questionType, setQuestionType] = useState<'mcq' | 'true_false' | 'descriptive' | 'mixed'>('mixed');

  const [isLoading, setIsLoading] = useState(true);
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchDocs = async () => {
      try {
        setIsLoading(true);
        const docs = await apiService.getDocuments();
        // Only allow ready documents
        const readyDocs = docs.filter(d => d.status === 'ready');
        setDocuments(readyDocs);
        
        // Default select first ready doc if none specified
        if (!initialDocId && readyDocs.length > 0) {
          setSelectedDocId(readyDocs[0].id);
        }
      } catch (err) {
        console.error(err);
        setError('Failed to fetch documents.');
      } finally {
        setIsLoading(false);
      }
    };
    fetchDocs();
  }, [initialDocId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (documents.length === 0) {
      setError('Please upload and process at least one document first.');
      return;
    }

    try {
      setIsGenerating(true);
      const generated = await apiService.generateQuiz({
        title,
        documentId: selectedDocId,
        questionCount,
        difficulty,
        type: questionType,
      });
      navigate(`/quiz/${generated.id}`);
    } catch (err) {
      console.error(err);
      setError('Failed to generate quiz. Please check parameters and try again.');
      setIsGenerating(false);
    }
  };

  if (isLoading) {
    return <LoadingSpinner size="lg" message="Loading configuration settings..." />;
  }

  if (isGenerating) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] max-w-md mx-auto text-center space-y-6 animate-pulse">
        <div className="relative">
          <div className="absolute inset-0 bg-brand-500/20 rounded-full animate-ping" />
          <div className="p-6 bg-brand-500 text-white rounded-3xl relative z-10">
            <Sparkles size={48} className="animate-spin-slow" />
          </div>
        </div>
        <div>
          <h2 className="text-2xl font-black text-slate-800 font-display">Crafting Quiz...</h2>
          <p className="text-sm text-slate-500 font-sans mt-2">
            Our AI model is extracting text nodes, building distractors, and writing rich step-by-step explanations.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-8 animate-fade-in">
      <div>
        <h1 className="text-3xl font-black text-slate-800 tracking-tight font-display mb-1 flex items-center gap-2">
          Create Quiz
        </h1>
        <p className="text-sm text-slate-500 font-medium">
          Customize difficulty levels, document context, and question formats to test your knowledge.
        </p>
      </div>

      {error && (
        <div className="p-4 bg-red-50 border border-red-100 rounded-2xl flex items-start gap-3 text-red-800">
          <AlertCircle size={20} className="shrink-0 text-red-500 mt-0.5" />
          <div className="text-sm text-left">{error}</div>
        </div>
      )}

      {documents.length === 0 ? (
        <div className="bg-white border border-slate-100 rounded-3xl p-8 text-center space-y-6 shadow-sm">
          <FileText size={48} className="mx-auto text-slate-300" />
          <div>
            <h3 className="text-lg font-bold text-slate-800 font-display">No Available Documents</h3>
            <p className="text-sm text-slate-500 mt-1 max-w-sm mx-auto">
              You need to upload and process a text document before generating customizable quizzes.
            </p>
          </div>
          <Button variant="primary" onClick={() => navigate('/upload')}>
            Go to Upload
          </Button>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="bg-white border border-slate-100 rounded-3xl p-6 md:p-8 shadow-sm space-y-6">
          {/* Quiz Title */}
          <div className="space-y-2">
            <label className="text-sm font-bold text-slate-700 font-sans">Quiz Title (Optional)</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 text-sm focus:outline-none focus:border-brand-500 transition-colors"
              placeholder="e.g. LLM Transformer Deep-Dive"
            />
          </div>

          {/* Document selection */}
          <div className="space-y-2">
            <label className="text-sm font-bold text-slate-700 font-sans">Source Document</label>
            <select
              value={selectedDocId}
              onChange={(e) => setSelectedDocId(e.target.value)}
              className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 text-sm focus:outline-none focus:border-brand-500 transition-colors"
            >
              {documents.map((doc) => (
                <option key={doc.id} value={doc.id}>
                  {doc.name}
                </option>
              ))}
            </select>
          </div>

          {/* Number of Questions */}
          <div className="space-y-2">
            <label className="text-sm font-bold text-slate-700 font-sans flex justify-between">
              <span>Number of Questions</span>
              <span className="text-brand-500 font-black">{questionCount}</span>
            </label>
            <input
              type="range"
              min="2"
              max="20"
              value={questionCount}
              onChange={(e) => setQuestionCount(parseInt(e.target.value))}
              className="w-full h-2 bg-slate-100 rounded-lg appearance-none cursor-pointer accent-brand-500"
            />
            <div className="flex justify-between text-[10px] text-slate-400 font-bold uppercase">
              <span>2 Questions</span>
              <span>10 Questions</span>
              <span>20 Questions</span>
            </div>
          </div>

          {/* Question Type */}
          <div className="space-y-2.5">
            <label className="text-sm font-bold text-slate-700 font-sans">Question Format</label>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[
                { name: 'Multiple Choice', value: 'mcq' },
                { name: 'True / False', value: 'true_false' },
                { name: 'Descriptive', value: 'descriptive' },
                { name: 'Mixed Format', value: 'mixed' },
              ].map((t) => (
                <button
                  type="button"
                  key={t.value}
                  onClick={() => setQuestionType(t.value as typeof questionType)}
                  className={`p-3 border rounded-xl text-xs font-bold text-center transition-all cursor-pointer ${
                    questionType === t.value
                      ? 'border-brand-500 bg-brand-50/30 text-brand-900 shadow-sm'
                      : 'border-slate-200 hover:border-brand-200 text-slate-600 bg-transparent'
                  }`}
                >
                  {t.name}
                </button>
              ))}
            </div>
          </div>

          {/* Difficulty */}
          <div className="space-y-2.5">
            <label className="text-sm font-bold text-slate-700 font-sans">Difficulty Level</label>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[
                { name: 'Easy', value: 'easy', desc: 'Recall basics' },
                { name: 'Medium', value: 'medium', desc: 'Conceptual' },
                { name: 'Hard', value: 'hard', desc: 'Advanced math/code' },
                { name: 'Adaptive', value: 'adaptive', desc: 'Climbs with score' },
              ].map((d) => (
                <button
                  type="button"
                  key={d.value}
                  onClick={() => setDifficulty(d.value as typeof difficulty)}
                  className={`p-3 border rounded-xl text-left transition-all cursor-pointer flex flex-col justify-between ${
                    difficulty === d.value
                      ? 'border-brand-500 bg-brand-50/30 text-brand-900 shadow-sm'
                      : 'border-slate-200 hover:border-brand-200 text-slate-600 bg-transparent'
                  }`}
                >
                  <span className="text-xs font-bold">{d.name}</span>
                  <span className="text-[9px] text-slate-400 mt-1 font-medium leading-none">{d.desc}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Submit */}
          <div className="pt-4 border-t border-slate-50">
            <Button
              type="submit"
              variant="primary"
              className="w-full justify-center"
              rightIcon={<ArrowRight size={16} />}
            >
              Generate AI Quiz
            </Button>
          </div>
        </form>
      )}
    </div>
  );
};

export default QuizConfig;
