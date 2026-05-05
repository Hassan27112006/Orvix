import { api } from "@/lib/api";

export const subscriptionService = {
  getCurrent: async () => {
    const response = await api.get("/api/subscriptions/current");
    return response.data;
  },

  getAllPlans: async () => {
    const response = await api.get("/api/subscriptions/plans");
    return response.data;
  },

  submitManualPayment: async (data: {
    method: string;
    transaction_id: string;
    screenshot_url: string;
    plan_id: number;
  }) => {
    const response = await api.post("/api/subscriptions/manual/submit", data);
    return response.data;
  }
};
