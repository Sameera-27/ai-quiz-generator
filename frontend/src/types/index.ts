export interface User {
  id: string;
  name: string;
  email: string;
  avatarUrl?: string;
  createdAt: string;
}

export interface Document {
  id: string;
  name: string;
  type: 'pdf' | 'docx' | 'txt';
  sizeBytes: number;
  uploadedAt: string;
  status: 'processing' | 'ready' | 'error';
  errorMessage?: string;
}

export type QuestionType = 'mcq' | 'true_false' | 'descriptive';

export interface Question {
  id: string;
  text: string;
  type: QuestionType;
  options?: string[]; // for mcq and true_false
  correctAnswer: string; // for mcq/true_false, or suggested key points for descriptive
  explanation: string;
}

export interface Quiz {
  id: string;
  title: string;
  documentId?: string;
  documentName?: string;
  questions: Question[];
  difficulty: 'easy' | 'medium' | 'hard' | 'adaptive';
  type: QuestionType | 'mixed';
  createdAt: string;
  timeLimitSeconds?: number;
}

export interface TopicPerformanceDetail {
  correct: number;
  total: number;
  percentage: number;
}

export interface QuizResult {
  id: string;
  quizId: string;
  quizTitle: string;
  score: number; // number of correct answers
  maxScore: number; // total number of questions
  accuracy: number; // percentage
  correctCount: number;
  incorrectCount: number;
  timeSpentSeconds: number;
  completedAt: string;
  topicPerformance: Record<string, TopicPerformanceDetail>;
  weakTopics: string[];
  strongTopics: string[];
}

export interface Flashcard {
  id: string;
  front: string;
  back: string;
  topic: string;
  isLearned?: boolean;
}

export interface ScoreHistoryEntry {
  date: string;
  score: number;
  accuracy: number;
}

export interface TopicPerformanceEntry {
  topic: string;
  accuracy: number;
}

export interface DifficultyPerformanceEntry {
  difficulty: string;
  accuracy: number;
  count: number;
}

export interface Analytics {
  overallScore: number; // overall accuracy average
  quizzesTaken: number;
  documentsUploaded: number;
  averageAccuracy: number;
  scoreHistory: ScoreHistoryEntry[];
  topicPerformance: TopicPerformanceEntry[];
  difficultyPerformance: DifficultyPerformanceEntry[];
  strongTopics: string[];
  weakTopics: string[];
  recommendations: string[];
}
