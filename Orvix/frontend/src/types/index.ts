// Shared TypeScript types matching Backend Pydantic Schemas

export interface Phase {
  id: number;
  name: string;
  order: number;
  difficulty: "easy" | "medium" | "hard" | "adaptive";
  status: "locked" | "unlocked" | "completed";
  topics: string[];
  skills: string[];
  estimated_days?: number;
  estimated_duration?: string;
  attempts?: number;
  best_score?: number;
  completed_at?: string;
}

export interface Question {
  index: number;
  type: "mcq" | "definition" | "coding";
  topic: string;
  question: string;
  options?: string[];
  points: number;
}

export interface TestResult {
  test_id: number;
  score: number;
  total_score: number;
  total_possible: number;
  passed: boolean;
  pass_threshold: number;
  attempts_remaining: number;
  next_phase_unlocked: boolean;
  weak_topics: string[];
  strong_topics: string[];
  adaptation: {
    pace: string;
    difficulty: string;
    recommendations: string[];
  };
  overall_feedback: string;
  detailed_results: any[];
}
