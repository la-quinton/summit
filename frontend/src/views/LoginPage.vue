<template>
  <div class="min-h-screen flex items-center justify-center px-6" style="background: var(--bg)">
    <button
      @click="router.push({ name: 'Home' })"
      class="fixed top-6 left-6 flex items-center gap-2 text-sm font-medium transition-colors duration-150"
      style="color: var(--text-muted)"
      @mouseover="$event.target.style.color = 'var(--text)'"
      @mouseleave="$event.target.style.color = 'var(--text-muted)'"
    >
      ← <span class="hidden sm:inline">Return to Home Page</span><span class="sm:hidden">Home</span>
    </button>

    <div class="w-full max-w-sm">
      <div class="mb-10">
        <p
          class="text-xs font-semibold tracking-widest uppercase mb-4"
          style="color: var(--accent); font-family: 'DM Mono', monospace"
        >
          Summit
        </p>
        <h1 class="text-3xl font-bold" style="color: var(--text)">Welcome back</h1>
        <p class="mt-2 text-sm" style="color: var(--text-muted)">Log in to continue training</p>
      </div>

      <div class="space-y-4">
        <div>
          <label
            class="block text-xs font-medium tracking-wider uppercase mb-2"
            style="color: var(--text-muted)"
          >
            Email
          </label>
          <input
            v-model="email"
            type="email"
            placeholder="you@example.com"
            autocomplete="email"
            class="w-full px-4 py-3 rounded-lg text-sm outline-none transition-all duration-200"
            style="
              background: var(--surface);
              border: 1px solid var(--border);
              color: var(--text);
              font-family: 'DM Mono', monospace;
            "
            @focus="$event.target.style.borderColor = 'var(--accent)'"
            @blur="$event.target.style.borderColor = 'var(--border)'"
          />
        </div>
        <div>
          <label
            class="block text-xs font-medium tracking-wider uppercase mb-2"
            style="color: var(--text-muted)"
          >
            Password
          </label>
          <input
            v-model="password"
            type="password"
            placeholder="••••••••"
            autocomplete="current-password"
            class="w-full px-4 py-3 rounded-lg text-sm outline-none transition-all duration-200"
            style="
              background: var(--surface);
              border: 1px solid var(--border);
              color: var(--text);
              font-family: 'DM Mono', monospace;
            "
            @focus="$event.target.style.borderColor = 'var(--accent)'"
            @blur="$event.target.style.borderColor = 'var(--border)'"
            @keyup.enter="handleLogin"
          />
        </div>
        <p v-if="error" class="text-xs py-2" style="color: var(--error)">
          {{ error }}
        </p>
        <button
          @click="handleLogin"
          :disabled="loading"
          class="w-full py-3 rounded-lg text-sm font-semibold tracking-wide transition-all duration-200 mt-2"
          style="background: var(--accent); color: #0a0a0a"
          @mouseover="$event.target.style.opacity = '0.85'"
          @mouseleave="$event.target.style.opacity = '1'"
        >
          {{ loading ? 'Logging in...' : 'Log In' }}
        </button>
      </div>

      <p class="mt-8 text-center text-sm" style="color: var(--text-muted)">
        No account?
        <a
          @click="goToRegister"
          class="cursor-pointer font-medium transition-colors duration-150"
          style="color: var(--accent)"
        >
          Register
        </a>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import { getProfile } from '@/services/progressService'

const email = ref('')
const password = ref('')
const loading = ref(false)
const error = ref(null)

const router = useRouter()
const authStore = useAuthStore()

async function handleLogin() {
  error.value = null
  loading.value = true
  try {
    await authStore.login(email.value, password.value)
    try {
      const profile = await getProfile()
      router.push({ name: profile.onboarding_completed ? 'Home' : 'Onboarding' })
    } catch {
      router.push({ name: 'Home' })
    }
  } catch (err) {
    error.value = err.response?.data?.detail || 'Login failed.'
  } finally {
    loading.value = false
  }
}

function goToRegister() {
  router.push({ name: 'Register' })
}
</script>
