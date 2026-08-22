import React from 'react';
import type { TopicPerformanceDetail } from '../types';

interface TopicPerformanceProps {
  performance: Record<string, TopicPerformanceDetail>;
}

export const TopicPerformance: React.FC<TopicPerformanceProps> = ({ performance }) => {
  const topics = Object.entries(performance);

  if (topics.length === 0) return null;

  const getBarColor = (percentage: number) => {
    if (percentage >= 80) return 'bg-emerald-500';
    if (percentage >= 50) return 'bg-amber-500';
    return 'bg-red-500';
  };

  const getBgColor = (percentage: number) => {
    if (percentage >= 80) return 'bg-emerald-50 text-emerald-700';
    if (percentage >= 50) return 'bg-amber-50 text-amber-700';
    return 'bg-red-50 text-red-700';
  };

  return (
    <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-4">
      <h3 className="text-lg font-bold text-slate-800 font-display">Performance by Topic</h3>
      <div className="space-y-4">
        {topics.map(([topic, detail]) => (
          <div key={topic} className="space-y-1.5">
            <div className="flex justify-between items-center text-sm">
              <span className="font-semibold text-slate-700 font-sans">{topic}</span>
              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-400 font-medium">
                  {detail.correct}/{detail.total} correct
                </span>
                <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${getBgColor(detail.percentage)}`}>
                  {detail.percentage}%
                </span>
              </div>
            </div>
            <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all duration-500 ${getBarColor(detail.percentage)}`}
                style={{ width: `${detail.percentage}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TopicPerformance;
