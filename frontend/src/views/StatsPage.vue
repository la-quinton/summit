<template>
  <AppLayout>
    <template #header-right>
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

    <div v-if="loading" class="flex items-center justify-center h-64">
      <div
        class="w-8 h-8 rounded-full border-2 animate-spin"
        style="border-color: var(--accent); border-top-color: transparent"
      />
    </div>

    <div v-else-if="error" class="text-center py-16">
      <p class="text-sm mb-6" style="color: var(--text-muted)">{{ error }}</p>
      <button
        @click="router.push({ name: 'Home' })"
        class="px-6 py-3 rounded-lg text-sm"
        style="border: 1px solid var(--border); color: var(--text)"
      >
        Go home
      </button>
    </div>

    <div v-else-if="stats.total_sessions === 0" class="text-center py-24">
      <p class="text-4xl mb-4">📊</p>
      <p class="text-lg font-semibold mb-2" style="color: var(--text)">No sessions yet</p>
      <p class="text-sm mb-8" style="color: var(--text-muted)">
        Complete a session to start tracking your progress.
      </p>
      <button
        @click="router.push({ name: 'Home' })"
        class="px-6 py-3 rounded-lg text-sm font-semibold"
        style="background: var(--accent); color: #0a0a0a"
      >
        Start training →
      </button>
    </div>

    <div v-else>
      <div class="mb-10">
        <h1 class="text-3xl font-bold mb-1" style="color: var(--text)">Your stats</h1>
        <p class="text-sm" style="color: var(--text-muted)">All time performance</p>
      </div>

      <!-- Summary cards -->
      <div class="grid grid-cols-3 gap-2 sm:gap-4 mb-10">
        <div
          class="rounded-xl p-3 sm:p-5"
          style="background: var(--surface); border: 1px solid var(--border)"
        >
          <p class="text-xs tracking-wider uppercase mb-2" style="color: var(--text-muted)">
            Sessions
          </p>
          <p
            class="text-xl sm:text-3xl font-bold"
            style="color: var(--text); font-family: 'DM Mono', monospace"
          >
            {{ stats.total_sessions }}
          </p>
        </div>
        <div
          class="rounded-xl p-3 sm:p-5"
          style="background: var(--surface); border: 1px solid var(--border)"
        >
          <p class="text-xs tracking-wider uppercase mb-2" style="color: var(--text-muted)">
            Problems
          </p>
          <p
            class="text-xl sm:text-3xl font-bold"
            style="color: var(--text); font-family: 'DM Mono', monospace"
          >
            {{ stats.total_problems }}
          </p>
        </div>
        <div
          class="rounded-xl p-3 sm:p-5"
          style="background: var(--surface); border: 1px solid var(--border)"
        >
          <p class="text-xs tracking-wider uppercase mb-2" style="color: var(--text-muted)">
            Accuracy
          </p>
          <p
            class="text-xl sm:text-3xl font-bold"
            style="font-family: 'DM Mono', monospace"
            :style="{ color: accuracyColor(stats.overall_accuracy) }"
          >
            {{ stats.overall_accuracy }}%
          </p>
        </div>
      </div>

      <!-- Chart -->
      <div
        v-if="stats.history.length > 1"
        class="rounded-xl p-4 sm:p-6 mb-10"
        style="background: var(--surface); border: 1px solid var(--border)"
      >
        <p class="text-xs tracking-wider uppercase mb-6" style="color: var(--text-muted)">
          Score over time
          <span style="color: var(--border)"> — </span>
          <span style="color: var(--text-muted)">last {{ stats.history.length }} sessions</span>
        </p>
        <div class="relative" style="height: 150px">
          <canvas ref="chartCanvas"></canvas>
        </div>
      </div>

      <div
        v-else-if="stats.history.length === 1"
        class="rounded-xl p-6 mb-10 text-center"
        style="background: var(--surface); border: 1px solid var(--border)"
      >
        <p class="text-sm" style="color: var(--text-muted)">
          Complete more sessions to see your progress chart.
        </p>
      </div>

      <!-- Technique breakdown -->
      <div
        v-if="stats.technique_breakdown.length"
        class="rounded-xl overflow-hidden mb-10"
        style="border: 1px solid var(--border)"
      >
        <div
          class="px-4 sm:px-5 py-4 border-b"
          style="background: var(--surface); border-color: var(--border)"
        >
          <p class="text-xs tracking-wider uppercase" style="color: var(--text-muted)">
            Technique breakdown
            <span class="ml-2 normal-case tracking-normal" style="color: var(--border)">—</span>
            <span class="ml-2 normal-case tracking-normal" style="color: var(--text-muted)">
              worst first
            </span>
          </p>
        </div>

        <div style="background: var(--surface)">
          <div
            v-for="(row, index) in stats.technique_breakdown"
            :key="row.technique"
            class="px-4 sm:px-5 py-4"
            :style="{
              borderBottom:
                index < stats.technique_breakdown.length - 1 ? '1px solid var(--border)' : 'none',
            }"
          >
            <div class="flex items-center justify-between mb-2">
              <span
                class="text-sm truncate mr-2"
                style="color: var(--text); font-family: 'DM Mono', monospace"
              >
                {{ row.technique }}
              </span>
              <div class="flex items-center gap-2 sm:gap-4 flex-shrink-0">
                <span class="text-xs" style="color: var(--text-muted)">
                  {{ row.correct }}/{{ row.total }}
                </span>
                <span
                  v-if="row.avg_seconds != null"
                  class="text-xs w-12 text-right"
                  style="color: var(--text-muted); font-family: 'DM Mono', monospace"
                  title="Average seconds per question"
                >
                  {{ row.avg_seconds }}s
                </span>
                <span
                  class="text-sm font-semibold w-14 text-right"
                  style="font-family: 'DM Mono', monospace"
                  :style="{ color: accuracyColor(row.accuracy) }"
                >
                  {{ row.accuracy }}%
                </span>
              </div>
            </div>
            <div
              class="h-0.5 w-full rounded-full overflow-hidden"
              style="background: var(--surface-2)"
            >
              <div
                class="h-full rounded-full transition-all duration-500"
                :style="{
                  width: row.accuracy + '%',
                  background: accuracyColor(row.accuracy),
                }"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import { getStats } from '@/services/sessionService'
import AppLayout from '@/components/AppLayout.vue'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(true)
const error = ref(null)
const stats = ref({
  total_sessions: 0,
  total_problems: 0,
  overall_accuracy: 0,
  history: [],
  technique_breakdown: [],
})

const chartCanvas = ref(null)

function logout() {
  authStore.logout()
  router.push({ name: 'Login' })
}

function accuracyColor(accuracy) {
  if (accuracy >= 80) return 'var(--accent)'
  if (accuracy >= 50) return '#f59e0b'
  return 'var(--error)'
}

async function renderChart(history) {
  await nextTick()
  if (!chartCanvas.value) return

  if (!window.Chart) {
    await new Promise((resolve, reject) => {
      const script = document.createElement('script')
      script.src = 'https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js'
      script.onload = resolve
      script.onerror = reject
      document.head.appendChild(script)
    })
  }

  const labels = history.map((h) => `#${h.session_number}`)
  const scores = history.map((h) => h.score)
  const accuracies = history.map((h) => h.accuracy)

  new window.Chart(chartCanvas.value, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Score',
          data: scores,
          borderColor: '#00e5c3',
          backgroundColor: 'rgba(0, 229, 195, 0.08)',
          borderWidth: 2,
          pointBackgroundColor: '#00e5c3',
          pointRadius: 3,
          pointHoverRadius: 5,
          tension: 0.3,
          fill: true,
          yAxisID: 'yScore',
        },
        {
          label: 'Accuracy %',
          data: accuracies,
          borderColor: '#f59e0b',
          backgroundColor: 'transparent',
          borderWidth: 1.5,
          borderDash: [4, 4],
          pointRadius: 0,
          pointHoverRadius: 4,
          tension: 0.3,
          fill: false,
          yAxisID: 'yAccuracy',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: {
          display: true,
          labels: {
            color: '#666666',
            font: { family: "'DM Mono', monospace", size: 11 },
            boxWidth: 12,
            padding: 16,
          },
        },
        tooltip: {
          backgroundColor: '#111111',
          borderColor: '#2a2a2a',
          borderWidth: 1,
          titleColor: '#f0f0f0',
          bodyColor: '#666666',
          titleFont: { family: "'DM Mono', monospace" },
          bodyFont: { family: "'DM Mono', monospace" },
          callbacks: {
            label: (ctx) => {
              if (ctx.datasetIndex === 0) return ` Score: ${ctx.raw}`
              return ` Accuracy: ${ctx.raw}%`
            },
          },
        },
      },
      scales: {
        x: {
          grid: { color: '#1a1a1a' },
          ticks: { color: '#666666', font: { family: "'DM Mono', monospace", size: 11 } },
        },
        yScore: {
          position: 'left',
          grid: { color: '#1a1a1a' },
          ticks: {
            color: '#666666',
            font: { family: "'DM Mono', monospace", size: 11 },
            precision: 0,
          },
        },
        yAccuracy: {
          position: 'right',
          min: 0,
          max: 100,
          grid: { drawOnChartArea: false },
          ticks: {
            color: '#666666',
            font: { family: "'DM Mono', monospace", size: 11 },
            callback: (v) => `${v}%`,
          },
        },
      },
    },
  })
}

onMounted(async () => {
  try {
    stats.value = await getStats()
    if (stats.value.history.length > 1) {
      await renderChart(stats.value.history)
    }
  } catch (err) {
    error.value = 'Failed to load stats.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>
