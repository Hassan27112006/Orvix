import { api } from "@/lib/api";

export const analyticsService = {
  getUserProgress: async () => {
    const response = await api.get("/api/v1/analytics/user/progress");
    return response.data;
  },

  trackEvent: async (eventType: string, data?: any) => {
    try {
      await api.post("/api/v1/analytics/track", { event_type: eventType, data });
    } catch (e) {
      console.error("Analytics tracking failed", e);
    }
  }
};
