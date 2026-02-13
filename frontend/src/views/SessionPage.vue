<style scoped>
input[type="number"]::-webkit-outer-spin-button,
input[type="number"]::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

input[type="number"] {
  appearance: textfield;
  -moz-appearance: textfield;
}
input::-webkit-outer-spin-button,
input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}
</style>

<template>
  <AppLayout>
    <div v-if="store.status === 'loading'" class="flex items-center justify-center h-64">
      <div
        class="w-8 h-8 rounded-full border-2 border-t-transparent animate-spin"
        style="border-color: var(--accent); border-top-color: transparent"
      />
    </div>

    <div v-else-if="store.status === 'active'">
      <!-- Score / timer row -->
      <div class="flex items-center justify-between mb-8 sm:mb-16">
        <div>
          <p class="text-xs tracking-wider uppercase mb-1" style="color: var(--text-muted)">
            Score
          </p>
          <p
            class="text-2xl sm:text-3xl font-bold"
            style="color: var(--text); font-family: 'DM Mono', monospace"
          >
            {{ store.score }}
          </p>
        </div>
        <div class="text-right">
          <p class="text-xs tracking-wider uppercase mb-1" style="color: var(--text-muted)">
            Time left
          </p>
          <p
            class="text-2xl sm:text-3xl font-bold"
            style="color: var(--text); font-family: 'DM Mono', monospace"
          >
            {{ formattedTime }}
          </p>
        </div>
      </div>

      <!-- Question + answer -->
      <div v-if="store.currentProblem" class="text-center">
        <p
          class="text-5xl sm:text-7xl font-bold mb-10 sm:mb-16 leading-none"
          style="color: var(--text); font-family: 'DM Mono', monospace; letter-spacing: -2px"
        >
          {{ store.currentProblem.question }}
        </p>
        <form @submit.prevent="handleSubmit" class="flex gap-3 max-w-sm mx-auto">
          <input
            v-model="userAnswer"
            type="number"
            placeholder="Answer"
            required
            autofocus
            class="flex-1 px-4 sm:px-5 py-4 sm:py-5 rounded-xl text-center text-xl sm:text-2xl font-bold outline-none transition-all duration-200"
            style="
              background: var(--surface);
              border: 2px solid var(--border);
              color: var(--text);
              font-family: 'DM Mono', monospace;
            "
            @focus="$event.target.style.borderColor = 'var(--accent)'"
            @blur="$event.target.style.borderColor = 'var(--border)'"
            @keydown="onKeyDown"
          />
          <button
            type="submit"
            class="px-5 sm:px-6 py-4 sm:py-5 rounded-xl text-lg sm:text-xl font-semibold transition-all duration-200"
            style="background: var(--accent); color: #0a0a0a"
            @mouseover="$event.target.style.opacity = '0.85'"
            @mouseleave="$event.target.style.opacity = '1'"
          >
            →
          </button>
        </form>
      </div>
    </div>

    <div v-else-if="store.status === 'complete'" class="text-center py-16">
      <p class="text-xs tracking-widest uppercase mb-4" style="color: var(--accent)">
        Session complete
      </p>
      <p class="text-5xl sm:text-6xl font-bold mb-8" style="font-family: 'DM Mono', monospace">
        {{ store.score }}
      </p>
      <button
        @click="goToResults"
        class="px-8 py-3 rounded-lg text-sm font-semibold transition-all duration-200"
        style="background: var(--accent); color: #0a0a0a"
      >
        View Results →
      </button>
    </div>

    <div v-else class="text-center py-16">
      <p class="mb-6 text-sm" style="color: var(--text-muted)">Something went wrong.</p>
      <button
        @click="restart"
        class="px-6 py-3 rounded-lg text-sm font-medium transition-all duration-200"
        style="border: 1px solid var(--border); color: var(--text)"
      >
        Try again
      </button>
    </div>
  </AppLayout>
</template>

<script setup>
import { computed, ref, onMounted, watch } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useSessionStore } from "../stores/sessionStore";

import AppLayout from "../components/AppLayout.vue";

const store = useSessionStore();
const router = useRouter();
const route = useRoute();

const userAnswer = ref("");

const formattedTime = computed(() => {
  const minutes = Math.floor(store.timeLeft / 60).toString().padStart(2, "0");
  const seconds = (store.timeLeft % 60).toString().padStart(2, "0");
  return `${minutes}:${seconds}`;
});

watch(
  () => store.status,
  (newStatus) => {
    if (newStatus === "complete") {
      router.push({ name: "Results", params: { id: store.session.id } });
    }
  }
);

onMounted(async () => {
  if (store.status === "idle") {
    if (!store.pendingConfig) {
      router.push({ name: 'Home' });
      return;
    }
    await store.startSession(store.pendingConfig, true);
  }
});

async function handleSubmit() {
  if (userAnswer.value === "") return;
  await store.submitAnswer(Number(userAnswer.value));
  userAnswer.value = "";
}

function goToResults() {
  router.push({ name: 'Results', params: { id: store.session.id } });
}

function restart() {
  if (!store.pendingConfig) {
    router.push({ name: 'Home' });
    return;
  }
  store.startSession(store.pendingConfig, true);
}

function onKeyDown(e) {
  const allowed = ['Backspace', 'Delete', 'ArrowLeft', 'ArrowRight', 'Tab', 'Enter'];
  if (allowed.includes(e.key)) return;
  if (e.key === '-' && e.target.selectionStart === 0) return;
  if (!/^\d$/.test(e.key)) e.preventDefault();
}
</script>
