import React from 'react';
import { FileText, HelpCircle, ArrowRight } from 'lucide-react';
import type { Quiz } from '../types';
import Button from './Button';

interface QuizCardProps {
  quiz: Quiz;
  onTakeQuiz: (id: string) => void;
}

export const QuizCard: React.FC<QuizCardProps> = ({ quiz, onTakeQuiz }) => {
  const difficultyColors = {
    easy: 'bg-emerald-50 text-emerald-700 border-emerald-100',
    medium: 'bg-amber-50 text-amber-700 border-amber-100',
    hard: 'bg-red-50 text-red-700 border-red-100',
    adaptive: 'bg-purple-50 text-purple-700 border-purple-100',
  };

  const formattedDate = new Date(quiz.createdAt).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });

  return (
    <div className="bg-white rounded-2xl border border-slate-100 p-6 shadow-sm hover-card-trigger flex flex-col justify-between h-full">
      <div className="space-y-4">
        <div className="flex justify-between items-start gap-2">
          <span className={`px-2.5 py-1 rounded-full text-xs font-semibold border ${difficultyColors[quiz.difficulty]}`}>
            {quiz.difficulty.toUpperCase()}
          </span>
          <span className="text-xs text-slate-400 font-medium">{formattedDate}</span>
        </div>

        <div className="space-y-2">
          <h3 className="text-lg font-bold text-slate-800 font-display line-clamp-2 leading-tight">
            {quiz.title}
          </h3>
          {quiz.documentName && (
            <div className="flex items-center gap-1.5 text-xs text-slate-500 font-medium">
              <FileText size={14} className="text-slate-400 shrink-0" />
              <span className="truncate">{quiz.documentName}</span>
            </div>
          )}
        </div>
      </div>

      <div className="mt-6 pt-4 border-t border-slate-50 flex items-center justify-between">
        <div className="flex items-center gap-1 text-slate-500 text-xs font-semibold">
          <HelpCircle size={14} />
          <span>{quiz.questions.length} Questions</span>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={() => onTakeQuiz(quiz.id)}
          rightIcon={<ArrowRight size={14} />}
        >
          Start Quiz
        </Button>
      </div>
    </div>
  );
};

export default QuizCard;
