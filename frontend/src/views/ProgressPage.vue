<template>
  <AppLayout>
    <div class="mb-8">
      <p class="text-xs tracking-widest uppercase mb-3" style="color: var(--accent)">Your learning</p>
      <h1 class="text-3xl sm:text-4xl font-bold mb-2" style="color: var(--text)">Progress & goals</h1>
      <p class="text-sm max-w-2xl" style="color: var(--text-muted)">
        Build consistency, revisit the skills that need attention and see how your mental maths is developing.
      </p>
    </div>

    <div v-if="loading" class="py-16 text-center text-sm" style="color: var(--text-muted)">Loading your progress…</div>
    <div v-else-if="error" class="rounded-xl p-5" style="background: var(--surface); color: var(--error)">{{ error }}</div>
    <div v-else-if="progress" class="space-y-6">
      <section class="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div v-for="metric in metrics" :key="metric.label" class="rounded-xl p-4" style="background: var(--surface); border: 1px solid var(--border)">
          <p class="text-xs mb-2" style="color: var(--text-muted)">{{ metric.label }}</p>
          <p class="text-2xl font-bold" style="font-family: 'DM Mono', monospace; color: var(--text)">{{ metric.value }}</p>
          <p class="text-xs mt-1" style="color: var(--text-muted)">{{ metric.detail }}</p>
        </div>
      </section>

      <section class="rounded-xl p-5 sm:p-6" style="background: var(--surface); border: 1px solid var(--border)">
        <div class="flex flex-wrap items-start justify-between gap-4 mb-4">
          <div>
            <p class="text-xs tracking-widest uppercase mb-2" style="color: var(--accent)">Daily practice goal</p>
            <h2 class="text-xl font-bold" style="color: var(--text)">{{ progress.today_minutes }} of {{ draftGoal }} minutes</h2>
          </div>
          <div class="flex flex-wrap gap-3">
            <label class="text-xs" style="color: var(--text-muted)">Daily target
              <select v-model.number="draftGoal" class="ml-2 rounded-md p-2" style="background: var(--surface-2); color: var(--text); border: 1px solid var(--border)">
                <option v-for="goal in [5,10,15,20,25,30,45,60]" :key="goal" :value="goal">{{ goal }} min</option>
              </select>
            </label>
            <label class="text-xs" style="color: var(--text-muted)">Session length
              <select v-model.number="draftDuration" class="ml-2 rounded-md p-2" style="background: var(--surface-2); color: var(--text); border: 1px solid var(--border)">
                <option :value="30">30 sec</option><option :value="60">1 min</option><option :value="90">90 sec</option><option :value="120">2 min</option><option :value="180">3 min</option><option :value="300">5 min</option>
              </select>
            </label>
          </div>
        </div>
        <div class="h-2 rounded-full overflow-hidden" style="background: var(--surface-2)"><div class="h-full rounded-full" :style="{ width: `${Math.min(100, progress.today_minutes / draftGoal * 100)}%`, background: 'var(--accent)' }" /></div>
        <div class="flex items-center justify-between gap-3 mt-4">
          <p class="text-xs" style="color: var(--text-muted)">{{ goalMessage }}</p>
          <button @click="saveGoal" :disabled="saving || (draftGoal === progress.profile.daily_goal_minutes && draftDuration === progress.profile.preferred_session_seconds)" class="px-4 py-2 rounded-lg text-xs font-semibold disabled:opacity-40" style="background: var(--accent); color: #07110f">{{ saving ? 'Saving…' : 'Save goal' }}</button>
        </div>
        <p v-if="saveMessage" class="text-xs mt-3" style="color: var(--accent)">{{ saveMessage }}</p>
      </section>

      <section class="rounded-xl p-5 sm:p-6" style="background: var(--surface); border: 1px solid var(--border)">
        <div class="flex items-center justify-between gap-3 mb-5">
          <div><p class="text-xs tracking-widest uppercase mb-1" style="color: var(--accent)">Next best step</p><h2 class="text-xl font-bold" style="color: var(--text)">{{ progress.recommendation.title }}</h2></div>
          <span class="text-xs rounded-full px-3 py-1" style="background: var(--accent-dim); color: var(--accent)">Recommended</span>
        </div>
        <p class="text-sm mb-4" style="color: var(--text-muted)">{{ progress.recommendation.reason }}</p>
        <button @click="startRecommended" :disabled="starting" class="px-5 py-3 rounded-lg text-sm font-semibold disabled:opacity-50" style="background: var(--accent); color: #07110f">{{ starting ? 'Preparing…' : 'Practise this technique →' }}</button>
        <p v-if="actionError" class="text-xs mt-3" style="color: var(--error)">{{ actionError }}</p>
      </section>

      <section class="rounded-xl p-5 sm:p-6" style="background: var(--surface); border: 1px solid var(--border)">
        <h2 class="text-lg font-bold mb-5" style="color: var(--text)">Last seven days</h2>
        <div class="grid grid-cols-7 gap-2 items-end" style="height: 120px">
          <div v-for="day in progress.weekly_activity" :key="day.date" class="h-full flex flex-col items-center justify-end gap-2">
            <span class="text-[10px]" style="color: var(--text-muted)">{{ day.attempts || '' }}</span>
            <div class="w-full max-w-8 rounded-t-md min-h-1" :style="{ height: `${Math.max(4, day.attempts / maxWeeklyAttempts * 76)}px`, background: day.attempts ? 'var(--accent)' : 'var(--surface-2)' }" />
            <span class="text-[10px]" style="color: var(--text-muted)">{{ weekday(day.date) }}</span>
          </div>
        </div>
      </section>

      <section class="rounded-xl p-5 sm:p-6" style="background: var(--surface); border: 1px solid var(--border)">
        <h2 class="text-lg font-bold mb-4" style="color: var(--text)">Technique mastery</h2>
        <p v-if="!progress.technique_mastery.length" class="text-sm" style="color: var(--text-muted)">Your technique breakdown will appear after your first practice answers.</p>
        <div v-for="item in progress.technique_mastery" :key="item.technique_id" class="py-3 border-b last:border-0" style="border-color: var(--border)">
          <div class="flex justify-between gap-3 mb-2"><span class="text-sm" style="color: var(--text)">{{ item.title }}</span><span class="text-xs capitalize" style="color: var(--text-muted)">{{ item.accuracy }}% · {{ item.level }}</span></div>
          <div class="h-1.5 rounded-full overflow-hidden" style="background: var(--surface-2)"><div class="h-full rounded-full" :style="{ width: `${item.accuracy}%`, background: item.accuracy >= 80 ? 'var(--accent)' : '#d6a344' }" /></div>
          <p class="text-[11px] mt-1" style="color: var(--text-muted)">{{ item.attempts }} answered questions</p>
        </div>
      </section>

      <section class="rounded-xl p-5 sm:p-6" style="background: var(--surface); border: 1px solid var(--border)">
        <h2 class="text-lg font-bold mb-4" style="color: var(--text)">Achievements</h2>
        <div class="grid sm:grid-cols-2 gap-3">
          <div v-for="award in progress.achievements" :key="award.id" class="rounded-lg p-3 flex gap-3" :style="{ background: 'var(--surface-2)', opacity: award.unlocked ? 1 : .55 }">
            <span class="text-xl">{{ award.unlocked ? '✦' : '◇' }}</span>
            <div><p class="text-sm font-semibold" style="color: var(--text)">{{ award.title }}</p><p class="text-xs mt-1" style="color: var(--text-muted)">{{ award.description }}</p></div>
          </div>
        </div>
      </section>

      <p class="text-xs leading-relaxed" style="color: var(--text-muted)">Mastery is an indicative practice signal, not a formal assessment. SUMMIT considers repeated attempts and accuracy; it will become more informative as you build a longer learning history.</p>
    </div>
  </AppLayout>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/components/AppLayout.vue'
import { getProgress, updateProfile } from '@/services/progressService'
import { useSessionStore } from '@/stores/sessionStore'

const router = useRouter()
const sessionStore = useSessionStore()
const progress = ref(null)
const loading = ref(true)
const error = ref(null)
const saving = ref(false)
const starting = ref(false)
const draftGoal = ref(10)
const draftDuration = ref(60)
const saveMessage = ref('')
const actionError = ref('')

const metrics = computed(() => [
  { label: 'Practice sessions', value: progress.value.total_sessions, detail: 'Sessions completed or started' },
  { label: 'Questions answered', value: progress.value.total_attempts, detail: 'Recorded attempts' },
  { label: 'Overall accuracy', value: `${progress.value.overall_accuracy}%`, detail: 'Across answered questions' },
  { label: 'Current streak', value: `${progress.value.current_streak} days`, detail: 'Consecutive active days' },
  { label: 'Personal best', value: `${progress.value.personal_best_score}`, detail: 'Correct in one session' },
  { label: 'Best session accuracy', value: `${progress.value.personal_best_accuracy}%`, detail: 'Highest single-session accuracy' },
  { label: 'Lessons completed', value: `${progress.value.completed_lessons}/${progress.value.total_lessons}`, detail: 'Technique lessons marked complete' },
])
const maxWeeklyAttempts = computed(() => Math.max(1, ...progress.value.weekly_activity.map((day) => day.attempts)))
const goalMessage = computed(() => progress.value.today_minutes >= draftGoal.value ? 'Daily goal reached. Excellent work.' : `${Math.max(0, draftGoal.value - progress.value.today_minutes)} more practice minutes to reach today's target.`)

function weekday(value) { return new Date(`${value}T12:00:00`).toLocaleDateString(undefined, { weekday: 'short' }).slice(0, 2) }

async function saveGoal() {
  saving.value = true
  saveMessage.value = ''
  try {
    const profile = await updateProfile({ daily_goal_minutes: draftGoal.value, preferred_session_seconds: draftDuration.value, onboarding_completed: true })
    progress.value.profile = profile
    saveMessage.value = 'Your daily goal has been saved.'
  } catch { saveMessage.value = 'Could not save your goal. Please try again.' }
  finally { saving.value = false }
}

async function startRecommended() {
  if (starting.value) return
  starting.value = true
  actionError.value = ''
  try {
    const config = { techniques: [progress.value.recommendation.technique_id], duration: progress.value.profile.preferred_session_seconds }
    sessionStore.pendingConfig = config
    const session = await sessionStore.startSession(config, true)
    router.push({ name: 'Session', params: { id: session.id } })
  } catch { actionError.value = 'Practice could not be started. Please try again.' }
  finally { starting.value = false }
}

onMounted(async () => {
  try {
    progress.value = await getProgress()
    draftGoal.value = progress.value.profile.daily_goal_minutes
    draftDuration.value = progress.value.profile.preferred_session_seconds
  } catch { error.value = 'Your progress could not be loaded. Please sign in again or try later.' }
  finally { loading.value = false }
})
</script>
