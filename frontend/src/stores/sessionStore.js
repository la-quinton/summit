import { defineStore } from "pinia";
import {
    createSession,
    getNextProblem,
    submitAnswer,
    getSession
} from "../services/sessionService";

let timerInterval = null;

function startTimer(store, endTime) {
    if (timerInterval) clearInterval(timerInterval);

    timerInterval = setInterval(() => {
        const remaining = Math.max(Math.floor((endTime - Date.now()) / 1000), 0);
        store.timeLeft = remaining;

        if (remaining <= 0) {
            clearInterval(timerInterval);
            timerInterval = null;
            store.status = "complete";
        }
    }, 1000);
}

export const useSessionStore = defineStore("session", {
    state: () => ({
        session: null,
        currentProblem: null,
        score: 0,
        status: "idle",
        timeLeft: 0,
        pendingConfig: null,
    }),

    actions: {
        async startSession(config, forceNew = false) {
            try {
                if (forceNew || this.status !== "idle") {
                    this.reset();
                }

                this.status = "loading";

                const session = await createSession(config);
                this.session = session;
                this.score = session.score;

                const endTime = new Date(session.end_time).getTime();
                this.timeLeft = Math.max(Math.floor((endTime - Date.now()) / 1000), 0);

                this.status = "active";
                startTimer(this, endTime);

                const problem = await getNextProblem(session.id);
                this.currentProblem = problem;

                return session;

            } catch (err) {
                console.error("Failed to start session:", err);
                this.status = "error";
                throw err;
            }
        },

        async fetchNextProblem() {
            if (!this.session) return;
            const problem = await getNextProblem(this.session.id);
            this.currentProblem = problem;
        },

        async submitAnswer(answer) {
            if (!this.session) return;

            try {
                const result = await submitAnswer(this.session.id, answer);
                this.score = result.current_score;

                if (result.session_complete) {
                    this.status = "complete";
                } else {
                    await this.fetchNextProblem();
                }
            } catch (err) {
                // If backend returns 400 (session expired), mark as complete
                if (err.response?.status === 400) {
                    this.status = "complete";
                } else {
                    throw err;
                }
            }
        },

        async loadSession(sessionId) {
            this.status = "loading";

            const session = await getSession(sessionId);
            this.session = session;
            this.score = session.score;

            const endTime = new Date(session.end_time).getTime();
            this.timeLeft = Math.max(Math.floor((endTime - Date.now()) / 1000), 0);

            if (this.timeLeft <= 0) {
                this.status = "complete";
                return;
            }

            this.status = "active";
            startTimer(this, endTime);
        },

        reset() {
            if (timerInterval) {
                clearInterval(timerInterval);
                timerInterval = null;
            }
            this.session = null;
            this.currentProblem = null;
            this.score = 0;
            this.status = "idle";
            this.timeLeft = 0;
        }
    }
});