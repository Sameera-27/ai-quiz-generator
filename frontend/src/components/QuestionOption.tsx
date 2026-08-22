import React from 'react';

interface QuestionOptionProps {
  optionText: string;
  index: number;
  isSelected: boolean;
  isCorrect?: boolean;
  isIncorrect?: boolean;
  disabled?: boolean;
  onClick: () => void;
}

export const QuestionOption: React.FC<QuestionOptionProps> = ({
  optionText,
  index,
  isSelected,
  isCorrect,
  isIncorrect,
  disabled = false,
  onClick,
}) => {
  const letters = ['A', 'B', 'C', 'D', 'E', 'F'];
  const letter = letters[index] || String(index + 1);

  let stateStyles = 'border-slate-200 hover:border-brand-300 hover:bg-brand-50/20 text-slate-800';
  let badgeStyles = 'bg-slate-100 text-slate-600';

  if (isSelected) {
    stateStyles = 'border-brand-500 bg-brand-50/40 text-brand-900 shadow-sm';
    badgeStyles = 'bg-brand-500 text-white';
  }

  if (isCorrect !== undefined || isIncorrect !== undefined) {
    if (isCorrect) {
      stateStyles = 'border-emerald-500 bg-emerald-50/50 text-emerald-900';
      badgeStyles = 'bg-emerald-500 text-white';
    } else if (isIncorrect) {
      stateStyles = 'border-red-500 bg-red-50/50 text-red-900';
      badgeStyles = 'bg-red-500 text-white';
    } else if (isSelected) {
      // selected but not correct or incorrect (meaning simple result view)
      stateStyles = 'border-slate-400 bg-slate-100/50 text-slate-700';
      badgeStyles = 'bg-slate-500 text-white';
    } else {
      // not selected, not correct (normal sibling during review)
      stateStyles = 'border-slate-100 opacity-60 text-slate-500';
      badgeStyles = 'bg-slate-50 text-slate-400';
    }
  }

  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className={`w-full flex items-center gap-4 p-4 border rounded-xl font-sans text-left transition-all duration-200 cursor-pointer disabled:pointer-events-none ${stateStyles}`}
    >
      <div className={`w-8 h-8 rounded-lg flex items-center justify-center font-bold text-sm shrink-0 transition-colors duration-200 ${badgeStyles}`}>
        {letter}
      </div>
      <span className="text-sm md:text-base font-medium leading-relaxed">{optionText}</span>
    </button>
  );
};

export default QuestionOption;
