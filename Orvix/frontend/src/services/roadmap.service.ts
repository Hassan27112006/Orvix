import { api } from "@/lib/api";

export interface Phase {
  id: number;
  name: string;
  order: number;
  difficulty: string;
  status: "locked" | "unlocked" | "in_progress" | "completed";
  topics: string[];
  skills: string[];
  estimated_duration?: string;
  estimated_days?: number;
  attempts: number;
  best_score?: number;
  completed_at?: string;
}

export interface AdaptiveRoadmap {
  roadmap_id: number;
  career_goal: string;
  experience_level: string;
  career_tag_progress: string;
  career_outcome?: string;
  industry_alignment?: string;
  phases: Phase[];
  created_at: string;
}

export interface TestQuestion {
  index: number;
  type: string;
  topic: string;
  question: string;
  options?: string[];
}

export interface TestResult {
  test_id: number;
  score: number;
  passed: boolean;
  pass_threshold: number;
  attempts_remaining: number;
  next_phase_unlocked: boolean;
  weak_topics: string[];
  strong_topics: string[];
  overall_feedback: string;
  detailed_results: Array<{
    index: number;
    is_correct: boolean;
    points_earned: number;
    points_possible: number;
    correct_answer?: string;
    explanation?: string;
  }>;
  extra_practice?: any;
}

export const roadmapService = {
  /** Generate a new adaptive roadmap */
  generate: async (careerGoal: string, level: string = "Beginner") => {
    const response = await api.post(
      "/api/v1/roadmap/generate",
      { career_goal: careerGoal, experience_level: level },
      { timeout: 120000 }
    );
    return response.data;
  },

  /** Get the user's latest active roadmap with all phases */
  getActive: async (): Promise<AdaptiveRoadmap | null> => {
    try {
      const response = await api.get("/api/v1/roadmap/active");
      return response.data;
    } catch (err: any) {
      if (err.response?.status === 404) return null;
      throw err;
    }
  },

  /** Get a single phase's details */
  getPhase: async (phaseId: number) => {
    const response = await api.get(`/api/v1/phase/${phaseId}`);
    return response.data;
  },

  /** Mark phase as ready for test — generates and returns test questions */
  completePhase: async (phaseId: number) => {
    const response = await api.post(`/api/v1/phase/${phaseId}/complete`, {}, { timeout: 90000 });
    return response.data;
  },

  /** Submit test answers for grading */
  submitTest: async (phaseId: number, answers: Array<{ index: number; answer: string }>) => {
    const response = await api.post(`/api/v1/phase/${phaseId}/test`, { answers }, { timeout: 120000 });
    return response.data;
  },

  /** Retry a failed phase test */
  retryTest: async (phaseId: number) => {
    const response = await api.post(`/api/v1/phase/${phaseId}/retry`, {}, { timeout: 90000 });
    return response.data;
  },

  /** Get insights / analytics */
  getInsights: async () => {
    const response = await api.get("/api/v1/insights");
    return response.data;
  },
};
