<template>
  <AppLayout>
    <div v-if="loading" class="flex items-center justify-center h-64">
      <div
        class="w-8 h-8 rounded-full border-2 animate-spin"
        style="border-color: var(--accent); border-top-color: transparent"
      />
    </div>

    <div v-else-if="error" class="text-center py-16">
      <p class="mb-6 text-sm" style="color: var(--text-muted)">{{ error }}</p>
      <button
        @click="goHome"
        class="px-6 py-3 rounded-lg text-sm"
        style="border: 1px solid var(--border); color: var(--text)"
      >
        Go home
      </button>
    </div>

    <div v-else>
      <!-- Score summary -->
      <div class="mb-10 sm:mb-12">
        <p
          class="text-xs tracking-widest uppercase mb-4"
          style="color: var(--accent); font-family: 'DM Mono', monospace"
        >
          Session complete
        </p>
        <div class="flex items-end gap-3 sm:gap-4 mb-2">
          <p
            class="text-6xl sm:text-8xl font-bold leading-none"
            style="color: var(--text); font-family: 'DM Mono', monospace"
          >
            {{ finalScore }}
          </p>
          <p class="text-xl sm:text-2xl mb-2 sm:mb-3" style="color: var(--text-muted)">
            / {{ totalQuestions }}
          </p>
        </div>
        <p class="text-sm" style="color: var(--text-muted)">
          {{ percentCorrect }}% accuracy
          <span v-if="session.techniques?.length" class="hidden sm:inline">
            · {{ session.techniques.join(', ') }}
          </span>
        </p>
      </div>

      <!-- Accuracy bar -->
      <div
        class="h-1 w-full rounded-full mb-10 sm:mb-12 overflow-hidden"
        style="background: var(--surface-2)"
      >
        <div
          class="h-full rounded-full transition-all duration-700"
          :style="{
            width: percentCorrect + '%',
            background:
              percentCorrect >= 80
                ? 'var(--accent)'
                : percentCorrect >= 50
                  ? '#f59e0b'
                  : 'var(--error)',
          }"
        />
      </div>

      <!-- Problem breakdown -->
      <div v-if="session.problems && session.problems.length" class="space-y-2 mb-10 sm:mb-12">
        <p class="text-xs tracking-wider uppercase mb-4" style="color: var(--text-muted)">
          Breakdown
        </p>
        <div
          v-for="(problem, index) in session.problems"
          :key="index"
          class="flex items-center justify-between px-3 sm:px-4 py-3 rounded-lg"
          :style="{
            background: 'var(--surface)',
            borderLeft:
              problem.user_answer === null
                ? '2px solid var(--border)'
                : problem.user_answer === problem.answer
                  ? '2px solid var(--accent)'
                  : '2px solid var(--error)',
          }"
        >
          <span class="text-sm" style="color: var(--text-muted); font-family: 'DM Mono', monospace">
            {{ problem.question }}
          </span>
          <div
            class="flex items-center gap-3 sm:gap-4 text-sm"
            style="font-family: 'DM Mono', monospace"
          >
            <span v-if="problem.user_answer === null" style="color: var(--text-muted)"> — </span>
            <span
              v-else
              :style="{
                color: problem.user_answer === problem.answer ? 'var(--accent)' : 'var(--error)',
              }"
            >
              {{ problem.user_answer }}
            </span>
            <span v-if="problem.user_answer !== problem.answer" style="color: var(--text-muted)">
              {{ problem.answer }}
            </span>
          </div>
        </div>
      </div>

      <!-- Guest sign-up banner — ABOVE the action buttons, not inside them -->
      <div
        v-if="!authStore.isLoggedIn"
        class="rounded-xl p-4 sm:p-5 mb-4 flex items-center justify-between gap-3 sm:gap-4"
        style="background: var(--accent-dim); border: 1px solid var(--accent)"
      >
        <div>
          <p class="text-sm font-semibold mb-1" style="color: var(--text)">Save your progress</p>
          <p class="text-xs" style="color: var(--text-muted)">
            Create a free account to track your scores over time.
          </p>
        </div>
        <button
          @click="router.push({ name: 'Register' })"
          class="px-3 sm:px-4 py-2 rounded-lg text-xs font-semibold flex-shrink-0 transition-all duration-150"
          style="background: var(--accent); color: #0a0a0a"
        >
          Sign up free
        </button>
      </div>

      <!-- Action buttons -->
      <div class="flex gap-3">
        <button
          @click="retrySession"
          class="flex-1 py-3 rounded-lg text-sm font-semibold transition-all duration-200"
          style="background: var(--accent); color: #0a0a0a"
        >
          Train again →
        </button>
        <button
          @click="goHome"
          class="px-4 sm:px-6 py-3 rounded-lg text-sm transition-all duration-200"
          style="border: 1px solid var(--border); color: var(--text)"
        >
          Home
        </button>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { useAuthStore } from '../stores/authStore'
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getSession } from '../services/sessionService'
import { useSessionStore } from '../stores/sessionStore'

import AppLayout from '../components/AppLayout.vue'

const authStore = useAuthStore()
const route = useRoute()
const router = useRouter()

const error = ref(null)
const finalScore = ref(0)
const loading = ref(true)
const sessionId = route.params.id
const session = ref({ techniques: [], problems: [] })
const store = useSessionStore()

const answeredProblems = computed(() =>
  session.value.problems.filter((p) => p.user_answer !== null),
)

const totalQuestions = computed(() => answeredProblems.value.length)

const percentCorrect = computed(() => {
  if (!answeredProblems.value.length) return 0
  const correct = answeredProblems.value.filter((p) => p.user_answer === p.answer).length
  return Math.round((correct / answeredProblems.value.length) * 100)
})

onMounted(async () => {
  try {
    const data = await getSession(sessionId)
    session.value = data
    finalScore.value = data.score || 0
  } catch (err) {
    error.value = 'Failed to load results. The session may have expired.'
    console.error('Failed to load session:', err)
  } finally {
    loading.value = false
  }
})

function goHome() {
  router.push({ name: 'Home' })
}

async function retrySession() {
  if (!session.value.techniques?.length || !session.value.duration) return
  const config = {
    techniques: session.value.techniques,
    duration: session.value.duration,
  }
  store.pendingConfig = config
  await store.startSession(config, true)
  router.push({ name: 'Session', params: { id: store.session.id } })
}
</script>
