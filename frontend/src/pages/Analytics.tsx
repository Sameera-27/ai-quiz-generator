import React, { useEffect, useState } from 'react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar,
  Cell
} from 'recharts';
import { 
  BarChart3, 
  TrendingUp, 
  Lightbulb, 
  ChevronUp, 
  ChevronDown 
} from 'lucide-react';
import { apiService } from '../services/api';
import type { Analytics as AnalyticsType } from '../types';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';

export const Analytics: React.FC = () => {
  const [analytics, setAnalytics] = useState<AnalyticsType | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        setIsLoading(true);
        const data = await apiService.getAnalytics();
        setAnalytics(data);
      } catch (err) {
        console.error(err);
        setError('Failed to fetch analytics reports.');
      } finally {
        setIsLoading(false);
      }
    };
    fetchAnalytics();
  }, []);

  if (isLoading) {
    return <LoadingSpinner size="lg" message="Reading learning analytics..." />;
  }

  if (error || !analytics) {
    return <ErrorMessage message={error || 'Failed to fetch analytics.'} />;
  }

  const COLORS = ['#7c3aed', '#ec4899', '#3b82f6', '#10b981', '#f59e0b', '#ef4444'];

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-black text-slate-800 tracking-tight font-display mb-1">
          Performance Analytics
        </h1>
        <p className="text-sm text-slate-500 font-medium">
          Comprehensive statistics and performance breakdowns compiled from your recent quiz runs.
        </p>
      </div>

      {/* Grid Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white border border-slate-100 rounded-3xl p-5 shadow-sm space-y-2">
          <p className="text-xs text-slate-400 font-bold uppercase tracking-wider">Overall Grade</p>
          <p className="text-3xl font-black text-slate-850 font-display">A-</p>
          <div className="text-[10px] text-emerald-600 font-bold flex items-center gap-0.5">
            <ChevronUp size={12} />
            <span>+4.2% since last week</span>
          </div>
        </div>

        <div className="bg-white border border-slate-100 rounded-3xl p-5 shadow-sm space-y-2">
          <p className="text-xs text-slate-400 font-bold uppercase tracking-wider">Avg Accuracy</p>
          <p className="text-3xl font-black text-slate-850 font-display">{analytics.averageAccuracy}%</p>
          <div className="text-[10px] text-emerald-600 font-bold flex items-center gap-0.5">
            <ChevronUp size={12} />
            <span>Above class average (74%)</span>
          </div>
        </div>

        <div className="bg-white border border-slate-100 rounded-3xl p-5 shadow-sm space-y-2">
          <p className="text-xs text-slate-400 font-bold uppercase tracking-wider">Quizzes Taken</p>
          <p className="text-3xl font-black text-slate-850 font-display">{analytics.quizzesTaken}</p>
          <p className="text-[10px] text-slate-400 font-semibold leading-none">Completed tests</p>
        </div>

        <div className="bg-white border border-slate-100 rounded-3xl p-5 shadow-sm space-y-2">
          <p className="text-xs text-slate-400 font-bold uppercase tracking-wider">Materials Uploaded</p>
          <p className="text-3xl font-black text-slate-850 font-display">{analytics.documentsUploaded}</p>
          <p className="text-[10px] text-slate-400 font-semibold leading-none">Parsed PDF, DOCX, TXT</p>
        </div>
      </div>

      {/* Main charts section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Score History Chart */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-slate-800 font-display flex items-center gap-2">
              <TrendingUp size={18} className="text-brand-500" />
              <span>Score History</span>
            </h3>
            <span className="text-[10px] uppercase font-bold text-slate-400">Last 6 runs</span>
          </div>

          <div className="h-64 w-full text-xs">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={analytics.scoreHistory} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="scoreColor" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#7c3aed" stopOpacity={0.2}/>
                    <stop offset="95%" stopColor="#7c3aed" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <XAxis dataKey="date" stroke="#94a3b8" />
                <YAxis domain={[0, 100]} stroke="#94a3b8" />
                <Tooltip />
                <Area type="monotone" dataKey="accuracy" stroke="#7c3aed" strokeWidth={2} fillOpacity={1} fill="url(#scoreColor)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Topic Breakdown Bar Chart */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-slate-800 font-display flex items-center gap-2">
              <BarChart3 size={18} className="text-pink-500" />
              <span>Topic Performance</span>
            </h3>
            <span className="text-[10px] uppercase font-bold text-slate-400">Accuracy %</span>
          </div>

          <div className="h-64 w-full text-xs">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.topicPerformance} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <XAxis dataKey="topic" stroke="#94a3b8" tick={{ fontSize: 9 }} />
                <YAxis domain={[0, 100]} stroke="#94a3b8" />
                <Tooltip />
                <Bar dataKey="accuracy" radius={[6, 6, 0, 0]}>
                  {analytics.topicPerformance.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Strengths & Weaknesses / Recommendations */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Strength & Weakness List */}
        <div className="lg:col-span-2 bg-white border border-slate-100 rounded-3xl p-6 shadow-sm grid grid-cols-1 sm:grid-cols-2 gap-8">
          {/* Strengths */}
          <div className="space-y-4">
            <h4 className="text-sm font-black text-emerald-700 uppercase tracking-wider flex items-center gap-1.5">
              <span className="p-1 bg-emerald-50 rounded-lg text-emerald-500 shrink-0">
                <ChevronUp size={14} />
              </span>
              <span>Strongest Areas</span>
            </h4>
            <div className="space-y-2">
              {analytics.strongTopics.map((topic, i) => (
                <div key={i} className="flex justify-between items-center p-3 bg-slate-50 rounded-xl text-sm text-slate-700 font-semibold">
                  <span>{topic}</span>
                  <span className="text-xs bg-emerald-50 border border-emerald-100 text-emerald-700 px-2 py-0.5 rounded-full font-bold">
                    Proficient
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Weaknesses */}
          <div className="space-y-4">
            <h4 className="text-sm font-black text-red-700 uppercase tracking-wider flex items-center gap-1.5">
              <span className="p-1 bg-red-50 rounded-lg text-red-500 shrink-0">
                <ChevronDown size={14} />
              </span>
              <span>Needs Review</span>
            </h4>
            <div className="space-y-2">
              {analytics.weakTopics.map((topic, i) => (
                <div key={i} className="flex justify-between items-center p-3 bg-slate-50 rounded-xl text-sm text-slate-700 font-semibold">
                  <span>{topic}</span>
                  <span className="text-xs bg-red-50 border border-red-100 text-red-700 px-2 py-0.5 rounded-full font-bold">
                    Practice
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Action Recommendations */}
        <div className="bg-slate-900 border border-slate-850 rounded-3xl p-6 text-white shadow-xl relative overflow-hidden flex flex-col justify-between">
          <div className="absolute -right-10 -bottom-10 w-40 h-40 bg-pink-500/20 rounded-full blur-3xl pointer-events-none" />
          
          <div className="space-y-4 relative z-10">
            <div className="flex items-center gap-2 text-pink-400">
              <Lightbulb size={20} className="fill-current" />
              <span className="text-xs font-bold uppercase tracking-wider">AI Study Advisor</span>
            </div>
            <h3 className="text-lg font-bold font-display leading-tight">
              Action Plan Recommendation
            </h3>
            
            <div className="space-y-3 pt-2">
              {analytics.recommendations.map((rec, i) => (
                <div key={i} className="flex items-start gap-2.5 text-xs text-slate-305 leading-relaxed font-medium">
                  <span className="w-1.5 h-1.5 bg-pink-400 rounded-full shrink-0 mt-1.5" />
                  <span>{rec}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="pt-6 border-t border-slate-800 relative z-10 text-center text-xs text-slate-500 font-bold">
            Diagnostics derived from {analytics.quizzesTaken} test models
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
