<template>
  <div class="min-h-screen flex items-center justify-center px-6" style="background: var(--bg)">
    <button
      @click="router.push({ name: 'Onboarding' })"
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
        <h1 class="text-3xl font-bold" style="color: var(--text)">Create account</h1>
        <p class="mt-2 text-sm" style="color: var(--text-muted)">
          Start training your mental maths
        </p>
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
            required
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
            required
            minlength="8"
            maxlength="72"
            placeholder="At least 8 characters"
            autocomplete="new-password"
            class="w-full px-4 py-3 rounded-lg text-sm outline-none transition-all duration-200"
            style="
              background: var(--surface);
              border: 1px solid var(--border);
              color: var(--text);
              font-family: 'DM Mono', monospace;
            "
            @focus="$event.target.style.borderColor = 'var(--accent)'"
            @blur="$event.target.style.borderColor = 'var(--border)'"
            @keyup.enter="handleRegister"
          />
        </div>
        <p v-if="error" class="text-xs py-2" style="color: var(--error)">
          {{ error }}
        </p>
        <button
          @click="handleRegister"
          :disabled="loading"
          class="w-full py-3 rounded-lg text-sm font-semibold tracking-wide transition-all duration-200 mt-2"
          style="background: var(--accent); color: #0a0a0a"
          @mouseover="$event.target.style.opacity = '0.85'"
          @mouseleave="$event.target.style.opacity = '1'"
        >
          {{ loading ? 'Creating account...' : 'Create Account' }}
        </button>
      </div>

      <p class="mt-8 text-center text-sm" style="color: var(--text-muted)">
        Already have an account?
        <a
          @click="goToLogin"
          class="cursor-pointer font-medium transition-colors duration-150"
          style="color: var(--accent)"
        >
          Log in
        </a>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

const email = ref('')
const password = ref('')
const loading = ref(false)
const error = ref(null)

const router = useRouter()
const authStore = useAuthStore()

async function handleRegister() {
  error.value = null
  if (password.value.length < 8) {
    error.value = 'Your password must contain at least 8 characters.'
    return
  }
  if (new TextEncoder().encode(password.value).length > 72) {
    error.value = 'Your password must be no more than 72 UTF-8 bytes.'
    return
  }
  loading.value = true
  try {
    await authStore.register(email.value, password.value)
    router.push({ name: 'Onboarding' })
  } catch (err) {
    error.value = err.response?.data?.detail || 'Registration failed.'
  } finally {
    loading.value = false
  }
}

function goToLogin() {
  router.push({ name: 'Login' })
}
</script>
