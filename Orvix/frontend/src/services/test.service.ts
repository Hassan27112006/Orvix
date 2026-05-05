import { api } from "@/lib/api";

export const testService = {
  /**
   * Generate a test for a phase (marks phase as "ready to test").
   * POST /api/v1/phase/{id}/complete → returns test questions
   */
  startTest: async (phaseId: number) => {
    const response = await api.post(`/api/v1/phase/${phaseId}/complete`);
    return response.data;
  },

  /**
   * Submit test answers for grading.
   * POST /api/v1/phase/{id}/test → returns score, pass/fail, weak topics
   */
  submitTest: async (phaseId: number, data: { answers: Array<{ index: number; answer: string }> }) => {
    const response = await api.post(`/api/v1/phase/${phaseId}/test`, data);
    return response.data;
  },

  /**
   * Retry a failed phase test (generates new questions).
   * POST /api/v1/phase/{id}/retry
   */
  retryPhase: async (phaseId: number) => {
    const response = await api.post(`/api/v1/phase/${phaseId}/retry`);
    return response.data;
  },

  /**
   * Get AI revision material for a phase.
   * GET /api/v1/phase/{id}/review
   */
  getPhaseReview: async (phaseId: number) => {
    const response = await api.get(`/api/v1/phase/${phaseId}/review`);
    return response.data;
  }
};
