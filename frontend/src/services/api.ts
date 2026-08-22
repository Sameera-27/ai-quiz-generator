import axios from 'axios';
import type { Document, Quiz, QuizResult, Flashcard, Analytics, Question } from '../types';
import { mockDocuments, mockQuizzes, mockQuizResults, mockFlashcards, mockAnalytics, mockPracticeQuestions } from '../data/mockData';

// We configure a default Axios instance, though we will return mock data for now.
const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Helper delay to simulate server response latency (e.g. 500ms)
const delay = (ms = 500) => new Promise((resolve) => setTimeout(resolve, ms));

// Keep local mutable state for mock data so the app actually feels interactive (e.g. upload files, take quizzes, complete flashcards)
let documents = [...mockDocuments];
let quizzes = [...mockQuizzes];
let quizResults = [...mockQuizResults];
let flashcards = [...mockFlashcards];
let analytics = { ...mockAnalytics };

export const apiService = {
  // Document Operations
  getDocuments: async (): Promise<Document[]> => {
    await delay(600);
    return [...documents];
  },

  uploadDocument: async (file: File): Promise<Document> => {
    await delay(1200);
    const newDoc: Document = {
      id: `doc-${Date.now()}`,
      name: file.name,
      type: file.name.endsWith('.docx') ? 'docx' : file.name.endsWith('.txt') ? 'txt' : 'pdf',
      sizeBytes: file.size,
      uploadedAt: new Date().toISOString(),
      status: 'ready',
    };
    documents.unshift(newDoc);
    analytics.documentsUploaded += 1;
    return newDoc;
  },

  deleteDocument: async (id: string): Promise<void> => {
    await delay(400);
    documents = documents.filter((d) => d.id !== id);
  },

  // Quiz Operations
  getQuizzes: async (): Promise<Quiz[]> => {
    await delay(500);
    return [...quizzes];
  },

  getQuiz: async (id: string): Promise<Quiz> => {
    await delay(400);
    const quiz = quizzes.find((q) => q.id === id);
    if (!quiz) {
      throw new Error(`Quiz with ID ${id} not found.`);
    }
    return { ...quiz };
  },

  generateQuiz: async (config: {
    title: string;
    documentId?: string;
    questionCount: number;
    difficulty: 'easy' | 'medium' | 'hard' | 'adaptive';
    type: 'mcq' | 'true_false' | 'descriptive' | 'mixed';
  }): Promise<Quiz> => {
    await delay(1500); // simulate LLM generation

    // Helper to generate generic mock questions based on selections
    const questions = Array.from({ length: config.questionCount }).map((_, i) => {
      const qType = config.type === 'mixed' 
        ? (i % 3 === 0 ? 'mcq' : i % 3 === 1 ? 'true_false' : 'descriptive') 
        : config.type;

      if (qType === 'mcq') {
        return {
          id: `q-gen-${Date.now()}-${i}`,
          text: `Sample generated Multiple-Choice Question ${i + 1} regarding selected topic?`,
          type: 'mcq' as const,
          options: ['Option A (Correct)', 'Option B', 'Option C', 'Option D'],
          correctAnswer: 'Option A (Correct)',
          explanation: 'This is the explanation for generated question ' + (i + 1) + '. It highlights why Option A is the correct answer.',
        };
      } else if (qType === 'true_false') {
        return {
          id: `q-gen-${Date.now()}-${i}`,
          text: `Sample generated True/False Question ${i + 1} asserting a fact about this topic.`,
          type: 'true_false' as const,
          options: ['True', 'False'],
          correctAnswer: 'True',
          explanation: 'This statement is true according to the study material provided.',
        };
      } else {
        return {
          id: `q-gen-${Date.now()}-${i}`,
          text: `Sample generated Descriptive Question ${i + 1}: Explain the core concept in your own words.`,
          type: 'descriptive' as const,
          correctAnswer: 'key points, core components, structural factors',
          explanation: 'For descriptive questions, compare your answer against these key elements to assess your correctness.',
        };
      }
    });

    const docName = documents.find(d => d.id === config.documentId)?.name || 'Custom Topic';

    const newQuiz: Quiz = {
      id: `quiz-${Date.now()}`,
      title: config.title || `Quiz on ${docName.replace(/\.[^/.]+$/, '')}`,
      documentId: config.documentId,
      documentName: docName,
      questions,
      difficulty: config.difficulty,
      type: config.type,
      createdAt: new Date().toISOString(),
      timeLimitSeconds: config.questionCount * 120,
    };

    quizzes.push(newQuiz);
    return newQuiz;
  },

  // Results & Analytics
  submitQuizResult: async (submitData: {
    quizId: string;
    answers: Record<string, string>;
    timeSpentSeconds: number;
  }): Promise<QuizResult> => {
    await delay(800);
    const quiz = quizzes.find((q) => q.id === submitData.quizId);
    if (!quiz) {
      throw new Error(`Quiz with ID ${submitData.quizId} not found.`);
    }

    let correctCount = 0;
    quiz.questions.forEach((q) => {
      const answer = submitData.answers[q.id];
      if (q.type === 'descriptive') {
        // Descriptive are always marked correct for mock simplicity, or checked for length
        if (answer && answer.trim().length > 5) correctCount++;
      } else {
        if (answer === q.correctAnswer) correctCount++;
      }
    });

    const maxScore = quiz.questions.length;
    const accuracy = Math.round((correctCount / maxScore) * 100);
    const incorrectCount = maxScore - correctCount;

    // Compile dynamic topic performance
    const topicPerformance: Record<string, { correct: number; total: number; percentage: number }> = {
      'General Knowledge': { correct: correctCount, total: maxScore, percentage: accuracy },
    };

    const newResult: QuizResult = {
      id: `res-${Date.now()}`,
      quizId: quiz.id,
      quizTitle: quiz.title,
      score: correctCount,
      maxScore,
      accuracy,
      correctCount,
      incorrectCount,
      timeSpentSeconds: submitData.timeSpentSeconds,
      completedAt: new Date().toISOString(),
      topicPerformance,
      weakTopics: accuracy < 70 ? ['General Concepts'] : [],
      strongTopics: accuracy >= 70 ? ['General Concepts'] : [],
    };

    quizResults.push(newResult);

    // Update global mock analytics
    analytics.quizzesTaken += 1;
    analytics.scoreHistory.push({
      date: new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
      score: correctCount,
      accuracy,
    });
    const totalAccuracy = quizResults.reduce((acc, r) => acc + r.accuracy, 0);
    analytics.averageAccuracy = Math.round(totalAccuracy / quizResults.length);
    analytics.overallScore = analytics.averageAccuracy;

    return newResult;
  },

  getQuizResults: async (): Promise<QuizResult[]> => {
    await delay(400);
    return [...quizResults];
  },

  getQuizResult: async (id: string): Promise<QuizResult> => {
    await delay(300);
    const result = quizResults.find((r) => r.id === id);
    if (!result) {
      throw new Error(`Quiz result with ID ${id} not found.`);
    }
    return { ...result };
  },

  // Flashcards
  getFlashcards: async (): Promise<Flashcard[]> => {
    await delay(400);
    return [...flashcards];
  },

  toggleFlashcardLearned: async (id: string): Promise<Flashcard> => {
    await delay(200);
    const index = flashcards.findIndex((f) => f.id === id);
    if (index === -1) {
      throw new Error(`Flashcard with ID ${id} not found.`);
    }
    flashcards[index] = {
      ...flashcards[index],
      isLearned: !flashcards[index].isLearned,
    };
    return { ...flashcards[index] };
  },

  createFlashcard: async (front: string, back: string, topic: string): Promise<Flashcard> => {
    await delay(500);
    const newCard: Flashcard = {
      id: `fc-${Date.now()}`,
      front,
      back,
      topic,
      isLearned: false,
    };
    flashcards.push(newCard);
    return newCard;
  },

  // Analytics
  getAnalytics: async (): Promise<Analytics> => {
    await delay(600);
    return { ...analytics };
  },

  // Practice Questions
  getPracticeQuestions: async (): Promise<Question[]> => {
    await delay(400);
    return [...mockPracticeQuestions];
  },
};

export default apiClient;
