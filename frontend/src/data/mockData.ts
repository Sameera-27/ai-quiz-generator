import type { User, Document, Quiz, QuizResult, Flashcard, Analytics, Question } from '../types';

export const mockUser: User = {
  id: 'u-1',
  name: 'Alex Developer',
  email: 'alex@hackathon.com',
  avatarUrl: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=100&q=80',
  createdAt: '2026-08-01T12:00:00Z',
};

export const mockDocuments: Document[] = [
  {
    id: 'doc-1',
    name: 'Introduction to Large Language Models.pdf',
    type: 'pdf',
    sizeBytes: 2453120,
    uploadedAt: '2026-08-20T10:30:00Z',
    status: 'ready',
  },
  {
    id: 'doc-2',
    name: 'Advanced React Design Patterns.docx',
    type: 'docx',
    sizeBytes: 1048576,
    uploadedAt: '2026-08-21T14:15:00Z',
    status: 'ready',
  },
  {
    id: 'doc-3',
    name: 'REST API Best Practices.txt',
    type: 'txt',
    sizeBytes: 45200,
    uploadedAt: '2026-08-22T08:00:00Z',
    status: 'processing',
  },
  {
    id: 'doc-4',
    name: 'System Design Interview Cheatsheet.pdf',
    type: 'pdf',
    sizeBytes: 4892010,
    uploadedAt: '2026-08-18T11:00:00Z',
    status: 'ready',
  },
  {
    id: 'doc-5',
    name: 'Broken Document Demo.pdf',
    type: 'pdf',
    sizeBytes: 15302,
    uploadedAt: '2026-08-15T09:00:00Z',
    status: 'error',
    errorMessage: 'Failed to extract text. File might be password-protected or corrupted.',
  }
];

export const mockQuizzes: Quiz[] = [
  {
    id: 'quiz-1',
    title: 'Large Language Models Foundations',
    documentId: 'doc-1',
    documentName: 'Introduction to Large Language Models.pdf',
    difficulty: 'medium',
    type: 'mixed',
    createdAt: '2026-08-20T10:35:00Z',
    timeLimitSeconds: 600,
    questions: [
      {
        id: 'q1-1',
        text: 'What is the main purpose of the "Attention mechanism" in Transformer architectures?',
        type: 'mcq',
        options: [
          'To limit the maximum sentence length',
          'To dynamically focus on different parts of the input sequence when generating output',
          'To speed up model training by discarding rare words',
          'To run the model on CPUs instead of GPUs'
        ],
        correctAnswer: 'To dynamically focus on different parts of the input sequence when generating output',
        explanation: 'The Attention mechanism allows the model to compute a distribution over the input tokens, allowing it to emphasize or de-emphasize relevant contextual words when predicting the next token.'
      },
      {
        id: 'q1-2',
        text: 'True or False: LLMs process entire words as single tokens, meaning the word "antigravity" counts as one token.',
        type: 'true_false',
        options: ['True', 'False'],
        correctAnswer: 'False',
        explanation: 'LLMs typically use sub-word tokenizers (like Byte-Pair Encoding or WordPiece) which split words into smaller parts. "antigravity" might be split into "anti", "grav", and "ity".'
      },
      {
        id: 'q1-3',
        text: 'Describe the phenomenon of "Hallucination" in AI language models.',
        type: 'descriptive',
        correctAnswer: 'generation of factually incorrect text, confident but false answers, lack of grounding in source data',
        explanation: 'Hallucination occurs when an LLM generates text that is grammatically correct and coherent, but factually false, misleading, or ungrounded in its training data or input context.'
      },
      {
        id: 'q1-4',
        text: 'Which of the following is NOT a common training phase of an LLM?',
        type: 'mcq',
        options: [
          'Pre-training (Unsupervised prediction)',
          'Supervised Fine-Tuning (SFT)',
          'Reinforcement Learning from Human Feedback (RLHF)',
          'Recursive Kernel Density Optimization (RKDO)'
        ],
        correctAnswer: 'Recursive Kernel Density Optimization (RKDO)',
        explanation: 'RKDO is a fabricated term. Pre-training, SFT, and RLHF are standard phases in state-of-the-art LLM development pipelines.'
      },
      {
        id: 'q1-5',
        text: 'True or False: Temperature parameter determines the randomness of LLM token selection. A temperature of 0 makes the model fully deterministic.',
        type: 'true_false',
        options: ['True', 'False'],
        correctAnswer: 'True',
        explanation: 'A temperature of 0 leads to greedy decoding, where the model always selects the token with the absolute highest probability, resulting in identical outputs for identical prompts.'
      }
    ]
  },
  {
    id: 'quiz-2',
    title: 'React Advanced Hooks & State',
    documentId: 'doc-2',
    documentName: 'Advanced React Design Patterns.docx',
    difficulty: 'hard',
    type: 'mcq',
    createdAt: '2026-08-21T14:20:00Z',
    timeLimitSeconds: 300,
    questions: [
      {
        id: 'q2-1',
        text: 'When using `useSyncExternalStore`, what does React guarantee?',
        type: 'mcq',
        options: [
          'It forces components to render synchronously on the main thread.',
          'It prevents visual tearing by subscribing to external data stores during concurrent rendering.',
          'It replaces the need for standard context and reducers completely.',
          'It synchronizes database tables in real-time with React state.'
        ],
        correctAnswer: 'It prevents visual tearing by subscribing to external data stores during concurrent rendering.',
        explanation: '`useSyncExternalStore` is a React hook recommended for subscribing to external stores in a way that is compatible with concurrent rendering features like transition updates.'
      },
      {
        id: 'q2-2',
        text: 'Which Hook is specifically designed to read values from a ref without triggering re-renders but preserving synchronous update values?',
        type: 'mcq',
        options: [
          'useLayoutEffect',
          'useInsertionEffect',
          'useDeferredValue',
          'useRef (native behavior)'
        ],
        correctAnswer: 'useRef (native behavior)',
        explanation: 'Mutating a `.current` property of a ref does not trigger a re-render. Reading it during rendering is generally discouraged unless it is for memoizing or tracking static instances.'
      }
    ]
  },
  {
    id: 'quiz-3',
    title: 'System Design Foundations',
    documentId: 'doc-4',
    documentName: 'System Design Interview Cheatsheet.pdf',
    difficulty: 'easy',
    type: 'true_false',
    createdAt: '2026-08-19T10:00:00Z',
    timeLimitSeconds: 180,
    questions: [
      {
        id: 'q3-1',
        text: 'True or False: Horizontal scaling (scaling out) refers to adding more power (CPU, RAM) to an existing single server.',
        type: 'true_false',
        options: ['True', 'False'],
        correctAnswer: 'False',
        explanation: 'Adding more power to a single server is Vertical Scaling (scaling up). Horizontal scaling refers to adding more server machines to the pool.'
      },
      {
        id: 'q3-2',
        text: 'True or False: A CDN (Content Delivery Network) reduces latency by serving static files from edge locations closer to the user.',
        type: 'true_false',
        options: ['True', 'False'],
        correctAnswer: 'True',
        explanation: 'CDNs cache assets at geographically distributed edge servers, cutting down the round-trip distance data needs to travel to reach the client.'
      }
    ]
  }
];

export const mockQuizResults: QuizResult[] = [
  {
    id: 'res-1',
    quizId: 'quiz-1',
    quizTitle: 'Large Language Models Foundations',
    score: 4,
    maxScore: 5,
    accuracy: 80,
    correctCount: 4,
    incorrectCount: 1,
    timeSpentSeconds: 245,
    completedAt: '2026-08-20T10:45:00Z',
    topicPerformance: {
      'Attention Mechanisms': { correct: 1, total: 1, percentage: 100 },
      'Tokenization': { correct: 0, total: 1, percentage: 0 },
      'Hallucinations': { correct: 1, total: 1, percentage: 100 },
      'Training Pipeline': { correct: 1, total: 1, percentage: 100 },
      'Decoding Parameters': { correct: 1, total: 1, percentage: 100 }
    },
    weakTopics: ['Tokenization'],
    strongTopics: ['Attention Mechanisms', 'Hallucinations', 'Training Pipeline', 'Decoding Parameters']
  },
  {
    id: 'res-2',
    quizId: 'quiz-3',
    quizTitle: 'System Design Foundations',
    score: 2,
    maxScore: 2,
    accuracy: 100,
    correctCount: 2,
    incorrectCount: 0,
    timeSpentSeconds: 65,
    completedAt: '2026-08-19T10:05:00Z',
    topicPerformance: {
      'Scaling': { correct: 1, total: 1, percentage: 100 },
      'CDNs': { correct: 1, total: 1, percentage: 100 }
    },
    weakTopics: [],
    strongTopics: ['Scaling', 'CDNs']
  }
];

export const mockFlashcards: Flashcard[] = [
  {
    id: 'fc-1',
    front: 'What does RAG stand for in the context of LLMs?',
    back: 'Retrieval-Augmented Generation. It is a technique that enhances an LLM by pulling relevant documents from an external knowledge base to ground its responses.',
    topic: 'Large Language Models',
    isLearned: true,
  },
  {
    id: 'fc-2',
    front: 'Explain the difference between Vertical Scaling and Horizontal Scaling.',
    back: 'Vertical scaling (scaling up) increases the resource capacity (CPU, RAM) of a single server. Horizontal scaling (scaling out) adds more servers to handle load concurrently.',
    topic: 'System Design',
    isLearned: false,
  },
  {
    id: 'fc-3',
    front: 'What is the purpose of React.memo?',
    back: 'It is a higher-order component that memoizes the rendered output of a component, preventing unnecessary re-renders if its props have not changed.',
    topic: 'React Advanced',
    isLearned: false,
  },
  {
    id: 'fc-4',
    front: 'What does the CAP theorem state?',
    back: 'A distributed data store can simultaneously provide at most two of the three guarantees: Consistency, Availability, and Partition Tolerance.',
    topic: 'System Design',
    isLearned: true,
  },
  {
    id: 'fc-5',
    front: 'What is "Fine-Tuning"?',
    back: 'The process of taking a pre-trained base model and training it further on a smaller, labeled, domain-specific dataset to adapt it for specific tasks.',
    topic: 'Large Language Models',
    isLearned: false,
  }
];

export const mockAnalytics: Analytics = {
  overallScore: 88,
  quizzesTaken: 8,
  documentsUploaded: 4,
  averageAccuracy: 86,
  scoreHistory: [
    { date: 'Aug 10', score: 80, accuracy: 80 },
    { date: 'Aug 12', score: 90, accuracy: 90 },
    { date: 'Aug 14', score: 75, accuracy: 75 },
    { date: 'Aug 16', score: 85, accuracy: 85 },
    { date: 'Aug 18', score: 100, accuracy: 100 },
    { date: 'Aug 20', score: 80, accuracy: 80 }
  ],
  topicPerformance: [
    { topic: 'Attention Mechanisms', accuracy: 92 },
    { topic: 'System Design Scaling', accuracy: 88 },
    { topic: 'React Hooks', accuracy: 85 },
    { topic: 'CDNs & Caching', accuracy: 95 },
    { topic: 'Tokenization', accuracy: 40 },
    { topic: 'CAP Theorem', accuracy: 78 }
  ],
  difficultyPerformance: [
    { difficulty: 'Easy', accuracy: 95, count: 3 },
    { difficulty: 'Medium', accuracy: 84, count: 4 },
    { difficulty: 'Hard', accuracy: 72, count: 1 }
  ],
  strongTopics: ['CDNs & Caching', 'Attention Mechanisms', 'System Design Scaling'],
  weakTopics: ['Tokenization', 'CAP Theorem', 'React Hooks'],
  recommendations: [
    'Review tokenization concepts (BPE, SentencePiece) in "Introduction to Large Language Models.pdf".',
    'Take a 5-question Easy quiz on React Hooks to reinforce state updates.',
    'Flashcard review on distributed database architectures (CAP Theorem).'
  ]
};

export const mockPracticeQuestions: Question[] = [
  {
    id: 'pq-1',
    text: 'What is the primary difference between server-side rendering (SSR) and static site generation (SSG)?',
    type: 'mcq',
    options: [
      'SSR generates pages at build time, while SSG generates pages on each request',
      'SSR generates pages on each request, while SSG generates pages at build time',
      'SSR works only with databases, while SSG does not support dynamic data at all',
      'SSG runs on the client browser, while SSR runs only on edge CDNs'
    ],
    correctAnswer: 'SSR generates pages on each request, while SSG generates pages at build time',
    explanation: 'SSR (Server-Side Rendering) compiles the HTML on the server for every incoming request, ensuring dynamic content is up-to-date. SSG (Static Site Generation) builds the HTML once during project compilation, which can then be instantly served from a CDN.'
  },
  {
    id: 'pq-2',
    text: 'True or False: In React, custom hooks can conditionally call other React hooks inside if-statements.',
    type: 'true_false',
    options: ['True', 'False'],
    correctAnswer: 'False',
    explanation: 'Hooks must always be called at the top level of your React function. Calling hooks conditionally violates the Rules of Hooks and can disrupt the order in which React tracks state hook calls.'
  },
  {
    id: 'pq-3',
    text: 'Describe the main function of a Load Balancer in system design architectures.',
    type: 'descriptive',
    correctAnswer: 'distributes traffic across servers, prevents single server overload, ensures high availability',
    explanation: 'A load balancer sits in front of a pool of servers and routes client requests to ensure no single server is overloaded. It increases system reliability, capacity, and fault tolerance.'
  },
  {
    id: 'pq-4',
    text: 'Which React hook should be used to memoize a function reference to prevent child components from re-rendering due to referential inequality?',
    type: 'mcq',
    options: [
      'useMemo',
      'useCallback',
      'useContext',
      'useReducer'
    ],
    correctAnswer: 'useCallback',
    explanation: 'useCallback returns a memoized version of the callback function that only changes if one of the dependencies has changed. This is useful when passing callbacks to optimized child components that rely on reference equality to prevent unnecessary renders.'
  },
  {
    id: 'pq-5',
    text: 'True or False: A relational database (RDBMS) is usually preferred over NoSQL databases when strict ACID transaction compliance is required.',
    type: 'true_false',
    options: ['True', 'False'],
    correctAnswer: 'True',
    explanation: 'Relational databases are structured, schema-bound, and prioritize absolute consistency and ACID properties, making them ideal for transaction-heavy financial or ledger systems.'
  }
];

