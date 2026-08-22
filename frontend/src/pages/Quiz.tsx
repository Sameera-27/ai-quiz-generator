import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Clock, HelpCircle, ChevronLeft, ChevronRight, Send } from 'lucide-react';
import { apiService } from '../services/api';
import type { Quiz as QuizType } from '../types';
import QuestionOption from '../components/QuestionOption';
import ProgressBar from '../components/ProgressBar';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import Button from '../components/Button';

export const Quiz: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [quiz, setQuiz] = useState<QuizType | null>(null);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [descriptiveInputs, setDescriptiveInputs] = useState<Record<string, string>>({});
  
  // Timer state
  const [timeSpent, setTimeSpent] = useState(0);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // Immediate Study Toggle
  const [showExplanation, setShowExplanation] = useState(false);

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchQuiz = async () => {
      if (!id) return;
      try {
        setIsLoading(true);
        const quizData = await apiService.getQuiz(id);
        setQuiz(quizData);
        
        // Start Timer
        timerRef.current = setInterval(() => {
          setTimeSpent((prev) => prev + 1);
        }, 1000);
      } catch (err: unknown) {
        console.error(err);
        setError('Quiz not found or failed to load.');
      } finally {
        setIsLoading(false);
      }
    };
    fetchQuiz();

    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [id]);

  const handleSelectOption = (questionId: string, option: string) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: option,
    }));
  };

  const handleDescriptiveChange = (questionId: string, value: string) => {
    setDescriptiveInputs((prev) => ({
      ...prev,
      [questionId]: value,
    }));
    setAnswers((prev) => ({
      ...prev,
      [questionId]: value, // also set in answers
    }));
  };

  const handleNext = () => {
    if (quiz && currentIdx < quiz.questions.length - 1) {
      setCurrentIdx((prev) => prev + 1);
      setShowExplanation(false);
    }
  };

  const handlePrev = () => {
    if (currentIdx > 0) {
      setCurrentIdx((prev) => prev - 1);
      setShowExplanation(false);
    }
  };

  const handleSubmitQuiz = async () => {
    if (!quiz) return;
    
    // Clear timer
    if (timerRef.current) clearInterval(timerRef.current);
    
    try {
      setIsSubmitting(true);
      const result = await apiService.submitQuizResult({
        quizId: quiz.id,
        answers,
        timeSpentSeconds: timeSpent,
      });
      navigate(`/results/${result.id}`);
    } catch (err) {
      console.error(err);
      alert('Failed to submit quiz.');
      setIsSubmitting(false);
    }
  };

  if (isLoading) {
    return <LoadingSpinner size="lg" message="Loading your quiz sheets..." />;
  }

  if (error || !quiz) {
    return <ErrorMessage message={error || 'Failed to load quiz details.'} />;
  }

  const currentQuestion = quiz.questions[currentIdx];
  const totalQuestions = quiz.questions.length;

  const formatTime = (totalSeconds: number) => {
    const mins = Math.floor(totalSeconds / 60);
    const secs = totalSeconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6 animate-fade-in">
      {/* Quiz Header Info */}
      <div className="bg-white border border-slate-100 rounded-2xl p-4 shadow-sm flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <span className="text-[10px] bg-brand-50 text-brand-600 font-black px-2 py-0.5 rounded-full uppercase">
            {quiz.difficulty} • {quiz.type}
          </span>
          <h2 className="text-base font-bold text-slate-800 font-display mt-1">
            {quiz.title}
          </h2>
        </div>
        <div className="flex items-center gap-2 text-slate-500 font-mono text-sm bg-slate-50 px-3 py-1.5 rounded-xl shrink-0">
          <Clock size={16} className="text-slate-400" />
          <span>{formatTime(timeSpent)}</span>
        </div>
      </div>

      {/* Progress */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-4">
        <ProgressBar value={currentIdx + 1} max={totalQuestions} label={`Question ${currentIdx + 1} of ${totalQuestions}`} showPercent={true} />
        
        {/* Question Text */}
        <div className="space-y-4 pt-2">
          <h3 className="text-lg md:text-xl font-bold text-slate-800 font-display leading-snug">
            {currentQuestion.text}
          </h3>
        </div>

        {/* Options / Text Input */}
        <div className="space-y-3 pt-2">
          {currentQuestion.type === 'descriptive' ? (
            <div className="space-y-2">
              <label className="text-xs font-bold text-slate-400 uppercase">Write your explanation response</label>
              <textarea
                value={descriptiveInputs[currentQuestion.id] || ''}
                onChange={(e) => handleDescriptiveChange(currentQuestion.id, e.target.value)}
                className="w-full h-32 p-4 bg-slate-50 border border-slate-200 rounded-2xl text-slate-800 text-sm focus:outline-none focus:border-brand-500 transition-colors"
                placeholder="Type your study response notes here..."
              />
            </div>
          ) : (
            currentQuestion.options?.map((option, idx) => (
              <QuestionOption
                key={option}
                optionText={option}
                index={idx}
                isSelected={answers[currentQuestion.id] === option}
                onClick={() => handleSelectOption(currentQuestion.id, option)}
                disabled={isSubmitting}
              />
            ))
          )}
        </div>

        {/* Explanation Helper */}
        {showExplanation ? (
          <div className="p-4 bg-brand-50 border border-brand-100 rounded-2xl space-y-2 mt-6">
            <h4 className="text-xs font-black text-brand-700 uppercase tracking-wider flex items-center gap-1.5">
              <HelpCircle size={14} />
              <span>Explanation Details</span>
            </h4>
            <p className="text-xs md:text-sm text-brand-900 leading-relaxed font-sans font-medium">
              {currentQuestion.explanation}
            </p>
          </div>
        ) : (
          <div className="text-right mt-4">
            <button
              type="button"
              onClick={() => setShowExplanation(true)}
              className="text-xs text-brand-500 hover:text-brand-600 font-bold uppercase tracking-wider cursor-pointer"
            >
              Reveal Explanation Details
            </button>
          </div>
        )}
      </div>

      {/* Control Buttons */}
      <div className="flex justify-between items-center">
        <Button
          variant="outline"
          onClick={handlePrev}
          disabled={currentIdx === 0 || isSubmitting}
          leftIcon={<ChevronLeft size={16} />}
        >
          Previous
        </Button>

        {currentIdx < totalQuestions - 1 ? (
          <Button
            variant="secondary"
            onClick={handleNext}
            disabled={isSubmitting}
            rightIcon={<ChevronRight size={16} />}
          >
            Next Question
          </Button>
        ) : (
          <Button
            variant="primary"
            onClick={handleSubmitQuiz}
            isLoading={isSubmitting}
            leftIcon={<Send size={16} />}
          >
            Submit Quiz
          </Button>
        )}
      </div>
    </div>
  );
};

export default Quiz;
