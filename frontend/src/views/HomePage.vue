<template>
  <AppLayout>
    <template #header-right>
      <div class="flex items-center gap-4">
        <template v-if="authStore.isLoggedIn">
          <button
            @click="logout"
            class="text-xs tracking-wider uppercase transition-colors duration-150"
            style="color: var(--text-muted); font-family: 'DM Mono', monospace"
            @mouseover="$event.target.style.color = 'var(--text)'"
            @mouseleave="$event.target.style.color = 'var(--text-muted)'"
          >
            Log out
          </button>
        </template>
        <template v-else>
          <a
            @click="router.push({ name: 'Login' })"
            class="text-xs tracking-wider uppercase cursor-pointer transition-colors duration-150"
            style="color: var(--text-muted); font-family: 'DM Mono', monospace"
            @mouseover="$event.target.style.color = 'var(--text)'"
            @mouseleave="$event.target.style.color = 'var(--text-muted)'"
          >
            Log in
          </a>
          <a
            @click="router.push({ name: 'Register' })"
            class="text-xs tracking-wider uppercase cursor-pointer px-3 py-1.5 rounded-md transition-all duration-150"
            style="background: var(--accent); color: #0a0a0a; font-family: 'DM Mono', monospace"
          >
            Sign up
          </a>
        </template>
      </div>
    </template>

    <div class="max-w-lg">
      <h1 class="text-3xl sm:text-4xl font-bold mb-2" style="color: var(--text)">
        Train your mind
      </h1>
      <p class="text-sm mb-10" style="color: var(--text-muted)">Pick a mode and start training.</p>

      <section v-if="dailyChallenge" class="rounded-xl p-4 sm:p-5 mb-6" style="background: var(--surface); border: 1px solid var(--border)">
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="min-w-0">
            <p class="text-xs tracking-widest uppercase mb-2" style="color: var(--accent)">Daily challenge · {{ dailyChallenge.date }}</p>
            <h2 class="text-lg font-bold mb-1" style="color: var(--text)">{{ dailyChallenge.title }}</h2>
            <p class="text-xs leading-relaxed max-w-xl" style="color: var(--text-muted)">{{ dailyChallenge.description }}</p>
          </div>
          <button @click="startDailyChallenge" :disabled="challengeLoading" class="px-4 py-2.5 rounded-lg text-xs font-semibold disabled:opacity-50" style="background: var(--accent); color: #07110f">{{ challengeLoading ? 'Preparing…' : 'Try today’s challenge →' }}</button>
        </div>
        <p v-if="challengeError" class="text-xs mt-3" style="color: var(--error)">{{ challengeError }}</p>
      </section>

      <!-- Mode tabs -->
      <div class="flex gap-1 mb-6 p-1 rounded-lg" style="background: var(--surface)">
        <button
          v-for="tab in availableTabs"
          :key="tab.key"
          @click="activeTab = tab.key"
          class="flex-1 py-2 text-xs font-semibold tracking-wider uppercase rounded-md transition-all duration-150"
          :style="{
            background: activeTab === tab.key ? 'var(--surface-2)' : 'transparent',
            color: activeTab === tab.key ? 'var(--text)' : 'var(--text-muted)',
            border: activeTab === tab.key ? '1px solid var(--border)' : '1px solid transparent',
          }"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- Preset mode card (Normal / Hard) -->
      <div
        v-if="activeTab === 'normal' || activeTab === 'hard'"
        class="rounded-xl p-4 sm:p-6 space-y-6"
        style="background: var(--surface); border: 1px solid var(--border)"
      >
        <div>
          <p class="text-sm font-semibold mb-1" style="color: var(--text)">
            {{ currentPreset.label }} mode
          </p>
          <p class="text-xs mb-4" style="color: var(--text-muted)">
            {{ currentPreset.description }}
          </p>
          <div class="flex flex-wrap gap-2 mb-4">
            <span
              v-for="t in currentPreset.techniques"
              :key="t"
              class="px-2.5 py-1 rounded-md text-xs"
              style="
                background: var(--accent-dim);
                color: var(--accent);
                font-family: 'DM Mono', monospace;
                border: 1px solid var(--accent);
              "
            >
              {{ t }}
            </span>
          </div>
        </div>

        <div>
          <label
            class="block text-xs font-medium tracking-wider uppercase mb-3"
            style="color: var(--text-muted)"
          >
            Duration — {{ duration }}s
          </label>
          <input
            type="range"
            v-model.number="duration"
            min="10"
            max="300"
            step="10"
            class="w-full cursor-pointer"
            style="accent-color: var(--accent)"
          />
          <div
            class="flex justify-between text-xs mt-1"
            style="color: var(--text-muted); font-family: 'DM Mono', monospace"
          >
            <span>10s</span>
            <span>5 min</span>
          </div>
        </div>

        <button
          @click="startSession"
          :disabled="loading"
          class="w-full py-4 rounded-lg font-semibold tracking-wide transition-all duration-200 text-sm"
          style="background: var(--accent); color: #0a0a0a"
          @mouseover="!loading && ($event.target.style.opacity = '0.85')"
          @mouseleave="$event.target.style.opacity = '1'"
        >
          {{ loading ? 'Starting...' : 'Start Session →' }}
        </button>
      </div>

      <!-- Custom mode card -->
      <div
        v-if="activeTab === 'custom'"
        class="rounded-xl p-4 sm:p-6 space-y-6"
        style="background: var(--surface); border: 1px solid var(--border)"
      >
        <div>
          <div class="flex items-center justify-between mb-3">
            <label
              class="text-xs font-medium tracking-wider uppercase"
              style="color: var(--text-muted)"
            >
              Techniques
            </label>
            <div class="flex gap-3">
              <button @click="selectAll" class="text-xs" style="color: var(--accent)">All</button>
              <button @click="selectNone" class="text-xs" style="color: var(--text-muted)">
                None
              </button>
            </div>
          </div>

          <div class="space-y-2">
            <label
              v-for="t in allTechniques"
              :key="t"
              class="flex items-center gap-3 px-3 py-2.5 rounded-lg cursor-pointer transition-colors duration-150"
              :style="{
                background: selectedTechniques.includes(t)
                  ? 'var(--accent-dim)'
                  : 'var(--surface-2)',
                border: selectedTechniques.includes(t)
                  ? '1px solid var(--accent)'
                  : '1px solid transparent',
              }"
            >
              <input type="checkbox" :value="t" v-model="selectedTechniques" class="hidden" />
              <div
                class="w-4 h-4 rounded flex items-center justify-center flex-shrink-0 transition-all duration-150"
                :style="{
                  background: selectedTechniques.includes(t) ? 'var(--accent)' : 'transparent',
                  border: selectedTechniques.includes(t)
                    ? '1px solid var(--accent)'
                    : '1px solid var(--border)',
                }"
              >
                <svg
                  v-if="selectedTechniques.includes(t)"
                  width="10"
                  height="8"
                  viewBox="0 0 10 8"
                  fill="none"
                >
                  <path
                    d="M1 4L3.5 6.5L9 1"
                    stroke="#0a0a0a"
                    stroke-width="1.5"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                </svg>
              </div>
              <span
                class="text-sm"
                :style="{
                  color: selectedTechniques.includes(t) ? 'var(--text)' : 'var(--text-muted)',
                  fontFamily: '\'DM Mono\', monospace',
                }"
              >
                {{ t }}
              </span>
            </label>
          </div>

          <p
            v-if="selectedTechniques.length === 0"
            class="text-xs mt-2"
            style="color: var(--error)"
          >
            Select at least one technique
          </p>
          <p v-else class="text-xs mt-2" style="color: var(--text-muted)">
            {{ selectedTechniques.length }} selected
          </p>
        </div>

        <div>
          <label
            class="block text-xs font-medium tracking-wider uppercase mb-3"
            style="color: var(--text-muted)"
          >
            Duration — {{ duration }}s
          </label>
          <input
            type="range"
            v-model.number="duration"
            min="10"
            max="300"
            step="10"
            class="w-full cursor-pointer"
            style="accent-color: var(--accent)"
          />
          <div
            class="flex justify-between text-xs mt-1"
            style="color: var(--text-muted); font-family: 'DM Mono', monospace"
          >
            <span>10s</span>
            <span>5 min</span>
          </div>
        </div>

        <button
          @click="startSession"
          :disabled="loading || selectedTechniques.length === 0"
          class="w-full py-4 rounded-lg font-semibold tracking-wide transition-all duration-200 text-sm"
          style="background: var(--accent); color: #0a0a0a"
          @mouseover="
            selectedTechniques.length > 0 && !loading && ($event.target.style.opacity = '0.85')
          "
          @mouseleave="$event.target.style.opacity = '1'"
        >
          {{ loading ? 'Starting...' : 'Start Session →' }}
        </button>
      </div>

      <p v-if="error" class="mt-4 text-xs" style="color: var(--error)">
        {{ error }}
      </p>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useSessionStore } from '@/stores/sessionStore'
import { useAuthStore } from '@/stores/authStore'
import { getTechniques } from '@/services/sessionService'
import { getDailyChallenge } from '@/services/progressService'
import { PRESETS } from '@/config/presets'
import AppLayout from '@/components/AppLayout.vue'

const router = useRouter()
const store = useSessionStore()
const authStore = useAuthStore()

const activeTab = ref('normal')

const availableTabs = computed(() => {
  const tabs = [
    { key: 'normal', label: 'Normal' },
    { key: 'hard', label: 'Hard' },
  ]
  if (authStore.isLoggedIn) {
    tabs.push({ key: 'custom', label: 'Custom' })
  }
  return tabs
})

const currentPreset = computed(() => PRESETS[activeTab.value] || PRESETS.normal)
const duration = ref(PRESETS.normal.duration)

watch(activeTab, (tab) => {
  if (tab === 'normal') duration.value = PRESETS.normal.duration
  else if (tab === 'hard') duration.value = PRESETS.hard.duration
  else duration.value = 120
})

const allTechniques = ref([])
const selectedTechniques = ref([])
const loading = ref(false)
const error = ref(null)
const dailyChallenge = ref(null)
const challengeLoading = ref(false)
const challengeError = ref('')

function logout() {
  authStore.logout()
  router.push({ name: 'Login' })
}

function selectAll() {
  selectedTechniques.value = [...allTechniques.value]
}

function selectNone() {
  selectedTechniques.value = []
}

onMounted(async () => {
  try { dailyChallenge.value = await getDailyChallenge() } catch { /* optional feature */ }
  if (authStore.isLoggedIn) {
    try {
      allTechniques.value = await getTechniques()
      selectedTechniques.value = allTechniques.value.length ? [allTechniques.value[0]] : []
    } catch {
      // techniques fetch is non-critical, silently ignore
    }
  }
})

async function startDailyChallenge() {
  if (!dailyChallenge.value || challengeLoading.value) return
  challengeLoading.value = true
  challengeError.value = ''
  try {
    const config = { techniques: [dailyChallenge.value.technique_id], duration: dailyChallenge.value.duration }
    store.pendingConfig = config
    const session = await store.startSession(config, true)
    router.push({ name: 'Session', params: { id: session.id } })
  } catch { challengeError.value = 'The daily challenge could not be started. Please try again.' }
  finally { challengeLoading.value = false }
}

async function startSession() {
  error.value = null
  loading.value = true
  try {
    store.reset()
    const techniques =
      activeTab.value === 'custom' ? selectedTechniques.value : currentPreset.value.techniques
    const config = { techniques, duration: duration.value }
    store.pendingConfig = config
    const session = await store.startSession(config, true)
    router.push({ name: 'Session', params: { id: session.id } })
  } catch {
    error.value = 'Failed to start session. Is your backend running?'
  } finally {
    loading.value = false
  }
}
</script>
