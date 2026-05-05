import { api } from "@/lib/api";

export const authService = {
  login: async (data: FormData) => {
    // Form data because FastAPI OAuth2PasswordRequestForm expects x-www-form-urlencoded
    const response = await api.post("/api/auth/login", data, {
      headers: {
        "Content-Type": "application/x-www-form-urlencoded"
      }
    });
    return response.data;
  },

  register: async (data: any) => {
    const response = await api.post("/api/auth/register", data);
    return response.data;
  },

  logout: async () => {
    const response = await api.post("/api/auth/logout");
    return response.data;
  },

  me: async () => {
    const response = await api.get("/api/auth/me");
    return response.data;
  }
};
