import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { RefreshCw, Check, AlertCircle } from 'lucide-react';
import { apiService } from '../services/api';
import type { QuizResult, Quiz } from '../types';
import ScoreCard from '../components/ScoreCard';
import TopicPerformance from '../components/TopicPerformance';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import Button from '../components/Button';

export const Results: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [result, setResult] = useState<QuizResult | null>(null);
  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchResultsData = async () => {
      if (!id) return;
      try {
        setIsLoading(true);
        const resultData = await apiService.getQuizResult(id);
        setResult(resultData);
        
        // Fetch corresponding quiz to show review options
        const quizData = await apiService.getQuiz(resultData.quizId);
        setQuiz(quizData);
      } catch (err) {
        console.error(err);
        setError('Result sheet not found.');
      } finally {
        setIsLoading(false);
      }
    };
    fetchResultsData();
  }, [id]);

  const handleRetake = () => {
    if (quiz) {
      navigate(`/quiz/${quiz.id}`);
    }
  };

  const handleBackToDashboard = () => {
    navigate('/dashboard');
  };

  if (isLoading) {
    return <LoadingSpinner size="lg" message="Compiling diagnostics report..." />;
  }

  if (error || !result) {
    return <ErrorMessage message={error || 'Failed to fetch result detail.'} />;
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8 animate-fade-in">
      {/* Title */}
      <div>
        <h1 className="text-3xl font-black text-slate-800 tracking-tight font-display mb-1">
          Quiz Results
        </h1>
        <p className="text-sm text-slate-500 font-medium">
          Analytics diagnostics report for <span className="text-slate-700 font-semibold">"{result.quizTitle}"</span>
        </p>
      </div>

      {/* Main stats layout */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* ScoreCard banner */}
        <div className="md:col-span-2 space-y-6">
          <ScoreCard
            score={result.score}
            maxScore={result.maxScore}
            accuracy={result.accuracy}
            correctCount={result.correctCount}
            incorrectCount={result.incorrectCount}
            timeSpentSeconds={result.timeSpentSeconds}
          />
        </div>

        {/* Topic Breakdown */}
        <div className="space-y-6">
          <TopicPerformance performance={result.topicPerformance} />
          
          {result.weakTopics.length > 0 && (
            <div className="p-5 bg-red-50 border border-red-100 rounded-3xl space-y-3">
              <h4 className="text-xs font-black text-red-700 uppercase tracking-wider flex items-center gap-1.5">
                <AlertCircle size={14} className="text-red-500" />
                <span>Weak Topics Detected</span>
              </h4>
              <ul className="text-xs text-red-650 font-medium space-y-1.5 list-disc pl-4">
                {result.weakTopics.map((topic, i) => (
                  <li key={i}>{topic}</li>
                ))}
              </ul>
              <Button
                variant="danger"
                size="sm"
                className="w-full justify-center text-xs mt-2"
                onClick={() => navigate('/quiz/config')}
              >
                Practice Weak Topics
              </Button>
            </div>
          )}
        </div>
      </div>

      {/* Question review */}
      {quiz && (
        <div className="space-y-6">
          <h2 className="text-xl font-black text-slate-800 font-display">Question Review</h2>
          <div className="space-y-6">
            {quiz.questions.map((question, qIdx) => {
              // Descriptive answers don't have standard correct/incorrect badges in same way
              const isDescriptive = question.type === 'descriptive';
              
              return (
                <div
                  key={question.id}
                  className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-4"
                >
                  <div className="flex justify-between items-start gap-4">
                    <h3 className="text-base font-bold text-slate-800 font-display leading-tight">
                      Q{qIdx + 1}: {question.text}
                    </h3>
                    <span className="text-[10px] uppercase font-bold text-slate-400 shrink-0 bg-slate-50 px-2 py-0.5 rounded">
                      {question.type}
                    </span>
                  </div>

                  {isDescriptive ? (
                    <div className="space-y-2 text-sm">
                      <div className="p-3.5 bg-slate-50 border border-slate-100 rounded-2xl text-slate-700">
                        <p className="text-xs font-bold text-slate-450 uppercase mb-1">Your response</p>
                        <p className="font-sans">Submitted descriptive notes response.</p>
                      </div>
                      <div className="p-3.5 bg-emerald-50/50 border border-emerald-100 rounded-2xl text-emerald-900">
                        <p className="text-xs font-bold text-emerald-600 uppercase mb-1">Key keywords suggested</p>
                        <p className="font-sans font-medium">{question.correctAnswer}</p>
                      </div>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                      {question.options?.map((option, oIdx) => {
                        const isCorrectOption = option === question.correctAnswer;
                        
                        return (
                          <div
                            key={option}
                            className={`flex items-center gap-3 p-3.5 border rounded-2xl text-sm ${
                              isCorrectOption
                                ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
                                : 'bg-slate-50/40 border-slate-100 text-slate-500'
                            }`}
                          >
                            <div
                              className={`w-6 h-6 rounded-lg flex items-center justify-center font-bold text-xs shrink-0 ${
                                isCorrectOption
                                  ? 'bg-emerald-500 text-white'
                                  : 'bg-slate-150 text-slate-400'
                              }`}
                            >
                              {String.fromCharCode(65 + oIdx)}
                            </div>
                            <span className="font-medium flex-1">{option}</span>
                            {isCorrectOption && <Check size={16} className="text-emerald-500 shrink-0" />}
                          </div>
                        );
                      })}
                    </div>
                  )}

                  {/* Explanation panel */}
                  <div className="p-4 bg-brand-50/30 border border-brand-100/50 rounded-2xl">
                    <p className="text-xs font-black text-brand-700 uppercase tracking-wider">Explanation Key</p>
                    <p className="text-xs md:text-sm font-medium text-brand-900 leading-relaxed font-sans mt-1">
                      {question.explanation}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Action Footer */}
      <div className="flex items-center justify-center gap-4 pt-4 border-t border-slate-100">
        <Button variant="primary" onClick={handleBackToDashboard}>
          Return to Dashboard
        </Button>
        <Button variant="outline" leftIcon={<RefreshCw size={16} />} onClick={handleRetake}>
          Retake Quiz
        </Button>
      </div>
    </div>
  );
};

export default Results;
