import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { useAuthStore } from '../stores/authStore'

// Mock the authService so tests don't make real HTTP requests
vi.mock('../services/authService', () => ({
  login: vi.fn(),
  register: vi.fn(),
}))

import { login, register } from '../services/authService'

describe('authStore', () => {
  beforeEach(() => {
    // Fresh pinia and cleared localStorage before each test
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
  })

  describe('initial state', () => {
    it('is not logged in when no token in localStorage', () => {
      const store = useAuthStore()
      expect(store.isLoggedIn).toBe(false)
    })

    it('is logged in when token exists in localStorage', () => {
      localStorage.setItem('token', 'existing-token')
      const store = useAuthStore()
      expect(store.isLoggedIn).toBe(true)
    })
  })

  describe('register', () => {
    it('stores token after successful registration', async () => {
      register.mockResolvedValue({ access_token: 'new-token' })
      const store = useAuthStore()
      await store.register('test@example.com', 'password123')
      expect(store.token).toBe('new-token')
      expect(store.isLoggedIn).toBe(true)
    })

    it('persists token to localStorage', async () => {
      register.mockResolvedValue({ access_token: 'persisted-token' })
      const store = useAuthStore()
      await store.register('test@example.com', 'password123')
      expect(localStorage.getItem('token')).toBe('persisted-token')
    })

    it('throws when registration fails', async () => {
      register.mockRejectedValue(new Error('Email taken'))
      const store = useAuthStore()
      await expect(store.register('taken@example.com', 'pass')).rejects.toThrow()
    })
  })

  describe('login', () => {
    it('stores token after successful login', async () => {
      login.mockResolvedValue({ access_token: 'login-token' })
      const store = useAuthStore()
      await store.login('test@example.com', 'password123')
      expect(store.token).toBe('login-token')
      expect(store.isLoggedIn).toBe(true)
    })

    it('persists token to localStorage', async () => {
      login.mockResolvedValue({ access_token: 'login-token' })
      const store = useAuthStore()
      await store.login('test@example.com', 'password123')
      expect(localStorage.getItem('token')).toBe('login-token')
    })

    it('throws when login fails', async () => {
      login.mockRejectedValue(new Error('Wrong password'))
      const store = useAuthStore()
      await expect(store.login('test@example.com', 'wrong')).rejects.toThrow()
    })
  })

  describe('logout', () => {
    it('clears token from state', async () => {
      login.mockResolvedValue({ access_token: 'token' })
      const store = useAuthStore()
      await store.login('test@example.com', 'pass')
      store.logout()
      expect(store.token).toBeNull()
      expect(store.isLoggedIn).toBe(false)
    })

    it('removes token from localStorage', async () => {
      login.mockResolvedValue({ access_token: 'token' })
      const store = useAuthStore()
      await store.login('test@example.com', 'pass')
      store.logout()
      expect(localStorage.getItem('token')).toBeNull()
    })
  })
})
