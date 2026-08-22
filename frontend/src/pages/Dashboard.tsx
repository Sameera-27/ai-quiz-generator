import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  FileText, 
  HelpCircle, 
  Award, 
  UploadCloud, 
  BookOpen, 
  ChevronRight, 
  Flame 
} from 'lucide-react';
import { apiService } from '../services/api';
import type { Quiz, Analytics } from '../types';
import QuizCard from '../components/QuizCard';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import Button from '../components/Button';

export const Dashboard: React.FC = () => {
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const loadDashboardData = async () => {
      try {
        setIsLoading(true);
        const [quizzesData, analyticsData] = await Promise.all([
          apiService.getQuizzes(),
          apiService.getAnalytics(),
        ]);
        setQuizzes(quizzesData);
        setAnalytics(analyticsData);
      } catch (err) {
        console.error(err);
        setError('Failed to fetch dashboard data.');
      } finally {
        setIsLoading(false);
      }
    };

    loadDashboardData();
  }, []);

  const handleTakeQuiz = (id: string) => {
    navigate(`/quiz/${id}`);
  };

  const handlePracticeWeakTopic = () => {
    navigate('/quiz/config');
  };

  if (isLoading) {
    return <LoadingSpinner size="lg" message="Preparing your dashboard..." />;
  }

  if (error) {
    return <ErrorMessage message={error} />;
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Welcome header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-black text-slate-800 tracking-tight font-display mb-1">
            Dashboard
          </h1>
          <p className="text-sm text-slate-500 font-medium">
            Welcome back! Here is a summary of your study progress.
          </p>
        </div>
        <Button
          variant="primary"
          leftIcon={<UploadCloud size={16} />}
          onClick={() => navigate('/upload')}
        >
          Upload Study Material
        </Button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
        {/* Docs */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 flex items-center gap-5 shadow-sm">
          <div className="p-4 bg-brand-50 text-brand-500 rounded-2xl shrink-0">
            <FileText size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-400 font-bold uppercase tracking-wider">Documents</p>
            <p className="text-3xl font-black text-slate-800 font-display mt-0.5">
              {analytics?.documentsUploaded || 0}
            </p>
          </div>
        </div>

        {/* Quizzes Taken */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 flex items-center gap-5 shadow-sm">
          <div className="p-4 bg-amber-50 text-amber-500 rounded-2xl shrink-0">
            <HelpCircle size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-400 font-bold uppercase tracking-wider">Quizzes Taken</p>
            <p className="text-3xl font-black text-slate-800 font-display mt-0.5">
              {analytics?.quizzesTaken || 0}
            </p>
          </div>
        </div>

        {/* Avg Score */}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 flex items-center gap-5 shadow-sm">
          <div className="p-4 bg-emerald-50 text-emerald-500 rounded-2xl shrink-0">
            <Award size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-400 font-bold uppercase tracking-wider">Average Score</p>
            <p className="text-3xl font-black text-slate-800 font-display mt-0.5">
              {analytics?.overallScore || 0}%
            </p>
          </div>
        </div>
      </div>

      {/* Recommendations & Quick Actions split */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Side: Recent Quizzes */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-bold text-slate-800 font-display">Recent Quizzes</h2>
            <button
              type="button"
              onClick={() => navigate('/quiz/config')}
              className="text-xs font-bold text-brand-500 hover:text-brand-600 flex items-center gap-0.5 cursor-pointer"
            >
              <span>Create New</span>
              <ChevronRight size={14} />
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            {quizzes.slice(0, 4).map((quiz) => (
              <QuizCard key={quiz.id} quiz={quiz} onTakeQuiz={handleTakeQuiz} />
            ))}
            {quizzes.length === 0 && (
              <div className="col-span-2 text-center p-8 bg-white border border-slate-100 rounded-3xl text-slate-400">
                <p>No quizzes available yet. Create one by configuring settings or uploading a document.</p>
              </div>
            )}
          </div>
        </div>

        {/* Right Side: Weak Topics / Recommendations */}
        <div className="space-y-6">
          <h2 className="text-xl font-bold text-slate-800 font-display">Personalized Study Tips</h2>

          <div className="bg-slate-900 border border-slate-850 rounded-3xl p-6 text-white shadow-xl relative overflow-hidden flex flex-col justify-between h-80">
            {/* Ambient background accent */}
            <div className="absolute -right-10 -bottom-10 w-40 h-40 bg-brand-500/20 rounded-full blur-3xl pointer-events-none" />
            
            <div className="space-y-4 relative z-10">
              <div className="flex items-center gap-2 text-amber-400">
                <Flame size={20} className="fill-current" />
                <span className="text-xs font-bold uppercase tracking-wider">Weak-Topic Focus</span>
              </div>
              <h3 className="text-lg font-bold font-display leading-tight">
                Recommended review topics
              </h3>
              
              <div className="space-y-2">
                {analytics?.weakTopics && analytics.weakTopics.length > 0 ? (
                  analytics.weakTopics.map((topic, i) => (
                    <div key={i} className="flex items-center gap-2 text-sm text-slate-350">
                      <span className="w-1.5 h-1.5 bg-red-400 rounded-full shrink-0" />
                      <span>{topic}</span>
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-400">No weak topics recorded yet! Keep taking quizzes to populate diagnostics.</p>
                )}
              </div>
            </div>

            <div className="pt-6 border-t border-slate-800 relative z-10">
              <Button
                variant="primary"
                size="sm"
                className="w-full justify-center text-xs"
                onClick={handlePracticeWeakTopic}
                rightIcon={<ChevronRight size={14} />}
              >
                Practice Weak Topics
              </Button>
            </div>
          </div>

          <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-4">
            <div className="flex items-center gap-2.5 text-slate-700">
              <BookOpen size={20} className="text-brand-500" />
              <h3 className="font-bold text-sm uppercase tracking-wider text-slate-500">Flashcards Mastered</h3>
            </div>
            <p className="text-2xl font-black text-slate-800 font-display">2 / 5 Cards</p>
            <Button
              variant="outline"
              size="sm"
              className="w-full justify-center"
              onClick={() => navigate('/flashcards')}
            >
              Study Flashcards
            </Button>
          </div>

          <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-4">
            <div className="flex items-center gap-2.5 text-slate-700">
              <HelpCircle size={20} className="text-brand-500" />
              <h3 className="font-bold text-sm uppercase tracking-wider text-slate-500">Practice Questions</h3>
            </div>
            <p className="text-2xl font-black text-slate-800 font-display">5 Questions Ready</p>
            <Button
              variant="outline"
              size="sm"
              className="w-full justify-center"
              onClick={() => navigate('/practice')}
            >
              Practice Now
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
