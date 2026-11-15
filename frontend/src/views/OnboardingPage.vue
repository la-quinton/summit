<template>
  <div class="min-h-screen flex items-center justify-center px-4 py-10" style="background: var(--bg)">
    <div class="w-full max-w-xl rounded-2xl p-6 sm:p-8" style="background: var(--surface); border: 1px solid var(--border)">
      <p class="text-xs tracking-widest uppercase mb-3" style="color: var(--accent)">Welcome to SUMMIT</p>
      <h1 class="text-3xl font-bold mb-3" style="color: var(--text)">Build a practice habit that works for you.</h1>
      <p class="text-sm leading-relaxed mb-8" style="color: var(--text-muted)">SUMMIT teaches a mental strategy, explains why it works, then gives you focused practice. Choose a manageable daily goal to get started. You can change it any time.</p>

      <div class="mb-7">
        <label class="block text-xs tracking-wider uppercase mb-3" style="color: var(--text-muted)">Daily practice goal</label>
        <div class="grid grid-cols-4 gap-2">
          <button v-for="minutes in [5,10,15,20,30,45,60]" :key="minutes" @click="goal = minutes" class="py-3 rounded-lg text-sm font-semibold" :style="{ background: goal === minutes ? 'var(--accent-dim)' : 'var(--surface-2)', color: goal === minutes ? 'var(--accent)' : 'var(--text-muted)', border: `1px solid ${goal === minutes ? 'var(--accent)' : 'var(--border)'}` }">{{ minutes }}m</button>
        </div>
      </div>

      <div class="mb-8">
        <label class="block text-xs tracking-wider uppercase mb-3" style="color: var(--text-muted)">Preferred practice session</label>
        <div class="grid grid-cols-3 gap-2">
          <button v-for="seconds in [60,120,180]" :key="seconds" @click="duration = seconds" class="py-3 rounded-lg text-sm font-semibold" :style="{ background: duration === seconds ? 'var(--accent-dim)' : 'var(--surface-2)', color: duration === seconds ? 'var(--accent)' : 'var(--text-muted)', border: `1px solid ${duration === seconds ? 'var(--accent)' : 'var(--border)'}` }">{{ seconds / 60 }} min</button>
        </div>
      </div>

      <p v-if="error" class="text-xs mb-4" style="color: var(--error)">{{ error }}</p>
      <button @click="finish" :disabled="saving" class="w-full py-3 rounded-lg text-sm font-semibold disabled:opacity-50" style="background: var(--accent); color: #07110f">{{ saving ? 'Saving your plan…' : 'Start learning →' }}</button>
      <button @click="router.push({ name: 'Home' })" class="w-full py-3 mt-2 text-xs" style="color: var(--text-muted)">Skip for now</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { updateProfile } from '@/services/progressService'

const router = useRouter()
const goal = ref(10)
const duration = ref(60)
const saving = ref(false)
const error = ref('')

async function finish() {
  saving.value = true
  error.value = ''
  try {
    await updateProfile({ daily_goal_minutes: goal.value, preferred_session_seconds: duration.value, onboarding_completed: true })
    router.push({ name: 'Home' })
  } catch {
    error.value = 'Your preferences could not be saved. Please try again.'
  } finally {
    saving.value = false
  }
}
</script>
