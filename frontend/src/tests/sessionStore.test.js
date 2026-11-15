import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { useSessionStore } from '../stores/sessionStore'

vi.mock('../services/sessionService', () => ({
  createSession: vi.fn(),
  getNextProblem: vi.fn(),
  getSession: vi.fn(),
  submitAnswer: vi.fn(),
}))

import { createSession, getNextProblem, getSession, submitAnswer } from '../services/sessionService'

const mockSession = {
  id: 'session-123',
  score: 0,
  end_time: new Date(Date.now() + 60000).toISOString(), // 60 seconds from now
  duration: 60,
  techniques: ['2-digit Addition'],
  problems: [],
}

const mockProblem = {
  question: '23 + 45',
  answer: 68,
  user_answer: null,
}

describe('sessionStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    vi.useFakeTimers()
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  describe('initial state', () => {
    it('starts idle with no session', () => {
      const store = useSessionStore()
      expect(store.status).toBe('idle')
      expect(store.session).toBeNull()
      expect(store.score).toBe(0)
      expect(store.lastFeedback).toBeNull()
    })
  })

  describe('startSession', () => {
    it('sets status to active after starting', async () => {
      createSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)

      const store = useSessionStore()
      await store.startSession({ techniques: ['2-digit Addition'], duration: 60 })

      expect(store.status).toBe('active')
    })

    it('stores the session', async () => {
      createSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)

      const store = useSessionStore()
      await store.startSession({ techniques: ['2-digit Addition'], duration: 60 })

      expect(store.session).toEqual(mockSession)
    })

    it('fetches first problem', async () => {
      createSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)

      const store = useSessionStore()
      await store.startSession({ techniques: ['2-digit Addition'], duration: 60 })

      expect(store.currentProblem).toEqual(mockProblem)
    })

    it('sets status to error when createSession fails', async () => {
      createSession.mockRejectedValue(new Error('Network error'))

      const store = useSessionStore()
      await expect(
        store.startSession({ techniques: ['2-digit Addition'], duration: 60 })
      ).rejects.toThrow()

      expect(store.status).toBe('error')
    })
  })

  describe('submitAnswer', () => {
    it('updates score on correct answer', async () => {
      createSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)
      submitAnswer.mockResolvedValue({ correct: true, current_score: 1 })

      const store = useSessionStore()
      await store.startSession({ techniques: ['2-digit Addition'], duration: 60 })
      await store.submitAnswer(68)

      expect(store.score).toBe(1)
    })

    it('keeps the explanation visible until the user continues', async () => {
      createSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)
      submitAnswer.mockResolvedValue({
        correct: false,
        current_score: 0,
        correct_answer: 68,
        explanation: 'Split the tens and units.',
        solution_steps: ['20 + 40 = 60', '3 + 5 = 8', '60 + 8 = 68'],
      })

      const store = useSessionStore()
      await store.startSession({ techniques: ['2-digit Addition'], duration: 60 })
      await store.submitAnswer(67)

      expect(store.lastFeedback.correct).toBe(false)
      expect(store.lastFeedback.correct_answer).toBe(68)
      expect(getNextProblem).toHaveBeenCalledTimes(1)

      await store.continueAfterFeedback()
      expect(store.lastFeedback).toBeNull()
      expect(getNextProblem).toHaveBeenCalledTimes(2)
    })

    it('score does not increase on wrong answer', async () => {
      createSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)
      submitAnswer.mockResolvedValue({ correct: false, current_score: 0 })

      const store = useSessionStore()
      await store.startSession({ techniques: ['2-digit Addition'], duration: 60 })
      await store.submitAnswer(999)

      expect(store.score).toBe(0)
    })

    it('marks session complete when backend returns 400', async () => {
      createSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)
      submitAnswer.mockRejectedValue({ response: { status: 400 } })

      const store = useSessionStore()
      await store.startSession({ techniques: ['2-digit Addition'], duration: 60 })
      await store.submitAnswer(68)

      expect(store.status).toBe('complete')
    })
  })

  describe('resumeSession', () => {
    it('restores an existing session after a page reload', async () => {
      getSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)
      const store = useSessionStore()
      await store.resumeSession(mockSession.id)
      expect(store.status).toBe('active')
      expect(store.session).toEqual(mockSession)
      expect(store.currentProblem).toEqual(mockProblem)
    })
  })

  describe('reset', () => {
    it('returns store to idle state', async () => {
      createSession.mockResolvedValue(mockSession)
      getNextProblem.mockResolvedValue(mockProblem)

      const store = useSessionStore()
      await store.startSession({ techniques: ['2-digit Addition'], duration: 60 })
      store.reset()

      expect(store.status).toBe('idle')
      expect(store.session).toBeNull()
      expect(store.score).toBe(0)
      expect(store.currentProblem).toBeNull()
    })
  })
})