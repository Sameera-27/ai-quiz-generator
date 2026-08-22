import React, { useEffect, useState } from 'react';
import { ChevronLeft, ChevronRight, Plus } from 'lucide-react';
import { apiService } from '../services/api';
import type { Flashcard as FlashcardType } from '../types';
import Flashcard from '../components/Flashcard';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import Button from '../components/Button';

export const Flashcards: React.FC = () => {
  const [cards, setCards] = useState<FlashcardType[]>([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  // Form state
  const [frontText, setFrontText] = useState('');
  const [backText, setBackText] = useState('');
  const [topicText, setTopicText] = useState('');
  const [isAdding, setIsAdding] = useState(false);
  const [formError, setFormError] = useState('');

  const loadCards = async () => {
    try {
      setIsLoading(true);
      const data = await apiService.getFlashcards();
      setCards(data);
    } catch (err) {
      console.error(err);
      setError('Failed to fetch flashcards.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadCards();
  }, []);

  const handleNext = () => {
    if (currentIdx < cards.length - 1) {
      setCurrentIdx((prev) => prev + 1);
    }
  };

  const handlePrev = () => {
    if (currentIdx > 0) {
      setCurrentIdx((prev) => prev - 1);
    }
  };

  const handleMarkLearned = async (id: string) => {
    try {
      const updated = await apiService.toggleFlashcardLearned(id);
      setCards(cards.map((c) => (c.id === id ? updated : c)));
    } catch (err) {
      console.error(err);
      alert('Failed to update flashcard status.');
    }
  };

  const handleAddCard = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError('');

    if (!frontText || !backText || !topicText) {
      setFormError('Please fill in all flashcard fields.');
      return;
    }

    try {
      const newCard = await apiService.createFlashcard(frontText, backText, topicText);
      setCards([...cards, newCard]);
      
      // Reset form
      setFrontText('');
      setBackText('');
      setTopicText('');
      setIsAdding(false);
      
      // Focus on the newly added card
      setCurrentIdx(cards.length);
    } catch (err) {
      console.error(err);
      setFormError('Failed to create flashcard.');
    }
  };

  if (isLoading) {
    return <LoadingSpinner size="lg" message="Sorting flashcard decks..." />;
  }

  if (error) {
    return <ErrorMessage message={error} onRetry={loadCards} />;
  }

  const activeCard = cards[currentIdx];
  const masteredCount = cards.filter((c) => c.isLearned).length;

  return (
    <div className="max-w-4xl mx-auto space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-black text-slate-800 tracking-tight font-display mb-1 flex items-center gap-2">
            Flashcards
          </h1>
          <p className="text-sm text-slate-500 font-medium">
            Active recall review sessions. Tap cards to flip and reveal definitions.
          </p>
        </div>
        
        <div className="flex items-center gap-4">
          <span className="text-xs bg-slate-100 border border-slate-200 text-slate-600 px-3 py-1.5 rounded-xl font-bold">
            Mastered: {masteredCount} / {cards.length} cards
          </span>
          <Button
            variant="outline"
            size="sm"
            leftIcon={<Plus size={16} />}
            onClick={() => setIsAdding(!isAdding)}
          >
            {isAdding ? 'Close Builder' : 'Create Card'}
          </Button>
        </div>
      </div>

      {/* Builder Form */}
      {isAdding && (
        <form
          onSubmit={handleAddCard}
          className="bg-white border border-slate-100 rounded-3xl p-6 shadow-sm space-y-4 max-w-xl mx-auto animate-slide-up"
        >
          <h3 className="text-base font-bold text-slate-800 font-display">New Custom Flashcard</h3>
          {formError && <p className="text-xs text-red-500 font-bold">{formError}</p>}
          
          <div className="space-y-3">
            <div className="space-y-1">
              <label className="text-xs font-bold text-slate-450 uppercase">Topic / Category</label>
              <input
                type="text"
                value={topicText}
                onChange={(e) => setTopicText(e.target.value)}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 text-sm focus:outline-none focus:border-brand-500"
                placeholder="e.g. Machine Learning"
              />
            </div>
            
            <div className="space-y-1">
              <label className="text-xs font-bold text-slate-450 uppercase">Front Question</label>
              <input
                type="text"
                value={frontText}
                onChange={(e) => setFrontText(e.target.value)}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 text-sm focus:outline-none focus:border-brand-500"
                placeholder="e.g. What is overfitting?"
              />
            </div>

            <div className="space-y-1">
              <label className="text-xs font-bold text-slate-450 uppercase">Back Explanation</label>
              <textarea
                value={backText}
                onChange={(e) => setBackText(e.target.value)}
                className="w-full h-20 px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 text-sm focus:outline-none focus:border-brand-500"
                placeholder="e.g. A modeling error that occurs when a function is too closely fit to a limited set of data points..."
              />
            </div>
          </div>

          <div className="pt-2 flex justify-end gap-2">
            <Button variant="ghost" size="sm" onClick={() => setIsAdding(false)}>
              Cancel
            </Button>
            <Button type="submit" variant="primary" size="sm">
              Save Card
            </Button>
          </div>
        </form>
      )}

      {/* Main Flashcard Panel */}
      {cards.length > 0 && activeCard ? (
        <div className="space-y-6 flex flex-col items-center">
          {/* Card index tracker */}
          <div className="text-xs text-slate-400 font-bold uppercase tracking-wider">
            Card {currentIdx + 1} of {cards.length}
          </div>

          {/* Flashcard wrapper */}
          <div className="w-full py-4">
            <Flashcard card={activeCard} onMarkLearned={handleMarkLearned} />
          </div>

          {/* Controls */}
          <div className="flex justify-between items-center w-full max-w-lg pt-4 border-t border-slate-100">
            <Button
              variant="outline"
              size="sm"
              onClick={handlePrev}
              disabled={currentIdx === 0}
              leftIcon={<ChevronLeft size={16} />}
            >
              Previous
            </Button>

            <div className="w-24 h-1.5 bg-slate-100 rounded-full overflow-hidden">
              <div
                className="h-full bg-brand-500 rounded-full transition-all duration-300"
                style={{ width: `${((currentIdx + 1) / cards.length) * 100}%` }}
              />
            </div>

            <Button
              variant="outline"
              size="sm"
              onClick={handleNext}
              disabled={currentIdx === cards.length - 1}
              rightIcon={<ChevronRight size={16} />}
            >
              Next
            </Button>
          </div>
        </div>
      ) : (
        <div className="text-center py-12 bg-white border border-slate-100 rounded-3xl text-slate-400">
          No flashcards generated yet. Add your own cards using the builder above.
        </div>
      )}
    </div>
  );
};

export default Flashcards;
