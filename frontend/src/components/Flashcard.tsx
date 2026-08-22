import React, { useState } from 'react';
import { HelpCircle, RefreshCw } from 'lucide-react';
import type { Flashcard as FlashcardType } from '../types';

interface FlashcardProps {
  card: FlashcardType;
  onMarkLearned?: (id: string) => void;
}

export const Flashcard: React.FC<FlashcardProps> = ({ card, onMarkLearned }) => {
  const [isFlipped, setIsFlipped] = useState(false);

  const handleFlip = () => {
    setIsFlipped(!isFlipped);
  };

  return (
    <div className="w-full max-w-lg mx-auto flex flex-col items-center gap-4">
      {/* 3D card wrapper */}
      <div
        onClick={handleFlip}
        className="w-full h-80 cursor-pointer perspective-1000 group"
      >
        <div
          className={`relative w-full h-full duration-500 transform-style-3d transition-transform ${
            isFlipped ? 'rotate-y-180' : ''
          }`}
        >
          {/* Card Front */}
          <div className="absolute inset-0 bg-white border border-slate-100 rounded-3xl p-8 flex flex-col justify-between shadow-md backface-hidden">
            <div className="flex justify-between items-start">
              <span className="px-3 py-1 bg-brand-50 text-brand-600 rounded-full text-xs font-semibold uppercase tracking-wider">
                {card.topic}
              </span>
              <HelpCircle className="text-slate-300" size={24} />
            </div>

            <div className="text-center px-4">
              <p className="text-lg md:text-xl font-bold text-slate-800 font-display leading-snug">
                {card.front}
              </p>
            </div>

            <div className="flex items-center justify-center gap-2 text-slate-400 text-xs font-semibold group-hover:text-brand-500 transition-colors">
              <RefreshCw size={14} className="animate-spin-slow" />
              <span>Click card to reveal answer</span>
            </div>
          </div>

          {/* Card Back */}
          <div className="absolute inset-0 bg-slate-900 border border-slate-800 rounded-3xl p-8 flex flex-col justify-between shadow-md backface-hidden rotate-y-180 text-white">
            <div className="flex justify-between items-start">
              <span className="px-3 py-1 bg-slate-800 text-slate-300 rounded-full text-xs font-semibold uppercase tracking-wider">
                Explanation
              </span>
              <HelpCircle className="text-slate-700" size={24} />
            </div>

            <div className="overflow-y-auto max-h-40 text-center px-4 py-2">
              <p className="text-sm md:text-base font-medium text-slate-200 leading-relaxed font-sans">
                {card.back}
              </p>
            </div>

            <div className="flex items-center justify-center gap-2 text-slate-500 text-xs font-semibold">
              <RefreshCw size={14} />
              <span>Click card to show question</span>
            </div>
          </div>
        </div>
      </div>

      {onMarkLearned && (
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            onMarkLearned(card.id);
          }}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition-all border ${
            card.isLearned
              ? 'bg-emerald-50 text-emerald-700 border-emerald-200 hover:bg-emerald-100'
              : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50 hover:border-slate-300'
          }`}
        >
          {card.isLearned ? '✓ Marked as Mastered' : 'Mark as Mastered'}
        </button>
      )}
    </div>
  );
};

export default Flashcard;
