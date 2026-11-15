<template>
  <div class="min-h-screen flex flex-col" style="background: var(--bg)">
    <header class="border-b" style="border-color: var(--border)">
      <div class="max-w-3xl mx-auto px-4 sm:px-6 h-14 flex items-center justify-between">
        <router-link
          :to="{ name: 'Home' }"
          class="text-sm font-semibold tracking-widest uppercase transition-colors duration-150"
          style="color: var(--accent); font-family: 'DM Mono', monospace; text-decoration: none"
        >
          Summit
        </router-link>

        <div class="flex items-center gap-5">
          <router-link
            :to="{ name: 'Learn' }"
            class="text-xs tracking-wider uppercase transition-colors duration-150"
            style="font-family: 'DM Mono', monospace; text-decoration: none"
            :style="{
              color: $route.name === 'Learn' ? 'var(--accent)' : 'var(--text-muted)',
            }"
          >
            Learn
          </router-link>
          <router-link
            v-if="authStore.isLoggedIn"
            :to="{ name: 'Progress' }"
            class="text-xs tracking-wider uppercase transition-colors duration-150"
            style="font-family: 'DM Mono', monospace; text-decoration: none"
            :style="{ color: $route.name === 'Progress' ? 'var(--accent)' : 'var(--text-muted)' }"
          >
            Progress
          </router-link>
          <router-link
            v-if="authStore.isLoggedIn"
            :to="{ name: 'Stats' }"
            class="text-xs tracking-wider uppercase transition-colors duration-150"
            style="font-family: 'DM Mono', monospace; text-decoration: none"
            :style="{
              color: $route.name === 'Stats' ? 'var(--accent)' : 'var(--text-muted)',
            }"
          >
            Stats
          </router-link>

          <slot name="header-right" />
        </div>
      </div>
    </header>
    <main class="flex-1 max-w-3xl mx-auto px-4 sm:px-6 w-full py-8 sm:py-12">
      <slot />
    </main>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/authStore'
import { useRoute } from 'vue-router'

const authStore = useAuthStore()
const $route = useRoute()
</script>
