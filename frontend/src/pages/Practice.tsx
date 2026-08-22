import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { HelpCircle, ChevronLeft, ChevronRight, CheckCircle2 } from 'lucide-react';
import { apiService } from '../services/api';
import type { Question } from '../types';
import QuestionOption from '../components/QuestionOption';
import ProgressBar from '../components/ProgressBar';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import Button from '../components/Button';

export const Practice: React.FC = () => {
  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState<Record<string, string>>({});
  const [descriptiveInputs, setDescriptiveInputs] = useState<Record<string, string>>({});
  const [showExplanation, setShowExplanation] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchPracticeQuestions = async () => {
      try {
        setIsLoading(true);
        const data = await apiService.getPracticeQuestions();
        setQuestions(data);
      } catch (err) {
        console.error(err);
        setError('Failed to fetch practice questions.');
      } finally {
        setIsLoading(false);
      }
    };
    fetchPracticeQuestions();
  }, []);

  const handleSelectOption = (questionId: string, option: string) => {
    // Save selected answer
    setSelectedAnswers((prev) => ({
      ...prev,
      [questionId]: option,
    }));
    // Reveal correct/incorrect highlights and explanation immediately in practice mode
    setShowExplanation(true);
  };

  const handleDescriptiveSubmit = () => {
    // Show correct keywords and explanation
    setShowExplanation(true);
  };

  const handleNext = () => {
    if (currentIdx < questions.length - 1) {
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

  const handleFinish = () => {
    navigate('/dashboard');
  };

  if (isLoading) {
    return <LoadingSpinner size="lg" message="Loading practice sheet questions..." />;
  }

  if (error || questions.length === 0) {
    return <ErrorMessage message={error || 'No practice questions available.'} />;
  }

  const currentQuestion = questions[currentIdx];
  const totalQuestions = questions.length;
  const isLastQuestion = currentIdx === totalQuestions - 1;

  const currentSelection = selectedAnswers[currentQuestion.id];
  const hasAnswered = currentSelection !== undefined || (descriptiveInputs[currentQuestion.id]?.trim().length ?? 0) > 0 || showExplanation;

  return (
    <div className="max-w-3xl mx-auto space-y-6 animate-fade-in">
      {/* Header Info */}
      <div className="bg-white border border-slate-100 rounded-2xl p-4 shadow-sm flex justify-between items-center">
        <div>
          <span className="text-[10px] bg-brand-50 text-brand-600 font-black px-2 py-0.5 rounded-full uppercase">
            Practice Session
          </span>
          <h2 className="text-base font-bold text-slate-800 font-display mt-1">
            System Design & Frontend Architectures
          </h2>
        </div>
        <span className="text-xs text-slate-400 font-bold uppercase tracking-wider">
          Practice Mode
        </span>
      </div>

      {/* Progress & Content Card */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-6">
        <ProgressBar
          value={currentIdx + 1}
          max={totalQuestions}
          label={`Question ${currentIdx + 1} of ${totalQuestions}`}
          showPercent={true}
        />

        {/* Question Text */}
        <div className="space-y-4 pt-2">
          <h3 className="text-lg md:text-xl font-bold text-slate-800 font-display leading-snug">
            {currentQuestion.text}
          </h3>
        </div>

        {/* Question Options or descriptive area */}
        <div className="space-y-3 pt-2">
          {currentQuestion.type === 'descriptive' ? (
            <div className="space-y-3">
              <textarea
                value={descriptiveInputs[currentQuestion.id] || ''}
                onChange={(e) =>
                  setDescriptiveInputs((prev) => ({
                    ...prev,
                    [currentQuestion.id]: e.target.value,
                  }))
                }
                className="w-full h-32 p-4 bg-slate-50 border border-slate-200 rounded-2xl text-slate-800 text-sm focus:outline-none focus:border-brand-500 transition-colors"
                placeholder="Type your explanation answer here to self-assess..."
                disabled={showExplanation}
              />
              {!showExplanation && (
                <div className="text-right">
                  <Button
                    variant="primary"
                    size="sm"
                    onClick={handleDescriptiveSubmit}
                    disabled={!descriptiveInputs[currentQuestion.id]?.trim()}
                  >
                    Check Answer
                  </Button>
                </div>
              )}
            </div>
          ) : (
            currentQuestion.options?.map((option, idx) => {
              // Highlight rules in practice mode:
              // If not answered, regular option state.
              // If answered, show green border for correct answer, and red border if they chose the wrong answer.
              const isSelected = currentSelection === option;
              let isCorrect: boolean | undefined = undefined;
              let isIncorrect: boolean | undefined = undefined;

              if (hasAnswered) {
                const correctOption = currentQuestion.correctAnswer;
                isCorrect = option === correctOption;
                isIncorrect = isSelected && option !== correctOption;
              }

              return (
                <QuestionOption
                  key={option}
                  optionText={option}
                  index={idx}
                  isSelected={isSelected}
                  isCorrect={isCorrect}
                  isIncorrect={isIncorrect}
                  onClick={() => handleSelectOption(currentQuestion.id, option)}
                  disabled={hasAnswered}
                />
              );
            })
          )}
        </div>

        {/* Practice mode instant explanation panel */}
        {showExplanation ? (
          <div className="p-4 bg-brand-50 border border-brand-100 rounded-2xl space-y-2 mt-4 animate-slide-up">
            <h4 className="text-xs font-black text-brand-700 uppercase tracking-wider flex items-center gap-1.5">
              <HelpCircle size={14} />
              <span>Answer Key & Explanation</span>
            </h4>
            {currentQuestion.type === 'descriptive' && (
              <p className="text-xs font-semibold text-emerald-700 bg-emerald-50 border border-emerald-100 px-3 py-2 rounded-xl">
                <span className="font-bold uppercase text-[9px] block">Suggested Keywords:</span>
                {currentQuestion.correctAnswer}
              </p>
            )}
            <p className="text-xs md:text-sm text-brand-900 leading-relaxed font-sans font-medium mt-1">
              {currentQuestion.explanation}
            </p>
          </div>
        ) : (
          <div className="text-right mt-2">
            <button
              type="button"
              onClick={() => setShowExplanation(true)}
              className="text-xs text-brand-500 hover:text-brand-600 font-bold uppercase tracking-wider cursor-pointer"
            >
              Show Explanation
            </button>
          </div>
        )}
      </div>

      {/* Page Navigation controls */}
      <div className="flex justify-between items-center">
        <Button
          variant="outline"
          onClick={handlePrev}
          disabled={currentIdx === 0}
          leftIcon={<ChevronLeft size={16} />}
        >
          Previous
        </Button>

        {!isLastQuestion ? (
          <Button
            variant="secondary"
            onClick={handleNext}
            rightIcon={<ChevronRight size={16} />}
          >
            Next Question
          </Button>
        ) : (
          <Button
            variant="primary"
            onClick={handleFinish}
            leftIcon={<CheckCircle2 size={16} />}
          >
            Finish Session
          </Button>
        )}
      </div>
    </div>
  );
};

export default Practice;
