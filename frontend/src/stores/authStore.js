import { defineStore } from "pinia";
import { login, register } from "../services/authService";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    token: localStorage.getItem("token") || null,
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
  },

  actions: {
    async register(email, password) {
      const data = await register(email, password);
      this.token = data.access_token;
      localStorage.setItem("token", this.token);
    },

    async login(email, password) {
        const data = await login(email, password);
        this.token = data.access_token;
        localStorage.setItem("token", this.token);
    },
    
    logout() {
      this.token = null;
      localStorage.removeItem("token");
    },
  },
});