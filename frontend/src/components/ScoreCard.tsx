import React from 'react';
import { Award, CheckCircle, XCircle, Clock, Percent } from 'lucide-react';

interface ScoreCardProps {
  score: number;
  maxScore: number;
  accuracy: number;
  correctCount: number;
  incorrectCount: number;
  timeSpentSeconds: number;
}

export const ScoreCard: React.FC<ScoreCardProps> = ({
  score,
  maxScore,
  accuracy,
  incorrectCount,
  timeSpentSeconds,
}) => {
  const formatTime = (totalSeconds: number) => {
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;
    return minutes > 0 ? `${minutes}m ${seconds}s` : `${seconds}s`;
  };

  const getAccuracyComment = (acc: number) => {
    if (acc === 100) return 'Perfect Score! Magnificent!';
    if (acc >= 80) return 'Excellent work! You know this well.';
    if (acc >= 50) return 'Good effort! A bit of review will make it perfect.';
    return 'Keep practicing! Review the materials and try again.';
  };

  const getCommentColor = (acc: number) => {
    if (acc >= 80) return 'text-emerald-600';
    if (acc >= 50) return 'text-amber-600';
    return 'text-red-500';
  };

  return (
    <div className="bg-white border border-slate-100 rounded-3xl p-6 md:p-8 shadow-sm space-y-6">
      {/* Banner */}
      <div className="flex flex-col items-center text-center space-y-2">
        <div className="p-4 bg-brand-50 rounded-full text-brand-500 animate-bounce">
          <Award size={48} />
        </div>
        <h2 className="text-2xl font-black text-slate-800 font-display">Quiz Complete!</h2>
        <p className={`text-sm md:text-base font-bold ${getCommentColor(accuracy)}`}>
          {getAccuracyComment(accuracy)}
        </p>
      </div>

      {/* Grid Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {/* Accuracy */}
        <div className="bg-slate-50 rounded-2xl p-4 flex flex-col items-center justify-center text-center">
          <div className="text-slate-400 mb-1">
            <Percent size={18} />
          </div>
          <span className="text-2xl font-black text-slate-800 font-display">{accuracy}%</span>
          <span className="text-xs text-slate-500 font-medium">Accuracy</span>
        </div>

        {/* Score */}
        <div className="bg-slate-50 rounded-2xl p-4 flex flex-col items-center justify-center text-center">
          <div className="text-slate-400 mb-1">
            <CheckCircle size={18} className="text-emerald-500" />
          </div>
          <span className="text-2xl font-black text-slate-800 font-display">{score}/{maxScore}</span>
          <span className="text-xs text-slate-500 font-medium">Correct Answers</span>
        </div>

        {/* Incorrect */}
        <div className="bg-slate-50 rounded-2xl p-4 flex flex-col items-center justify-center text-center">
          <div className="text-slate-400 mb-1">
            <XCircle size={18} className="text-red-500" />
          </div>
          <span className="text-2xl font-black text-slate-800 font-display">{incorrectCount}</span>
          <span className="text-xs text-slate-500 font-medium">Incorrect Answers</span>
        </div>

        {/* Time Spent */}
        <div className="bg-slate-50 rounded-2xl p-4 flex flex-col items-center justify-center text-center">
          <div className="text-slate-400 mb-1">
            <Clock size={18} />
          </div>
          <span className="text-2xl font-black text-slate-800 font-display">{formatTime(timeSpentSeconds)}</span>
          <span className="text-xs text-slate-500 font-medium">Time Spent</span>
        </div>
      </div>
    </div>
  );
};

export default ScoreCard;
