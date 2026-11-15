import { createRouter, createWebHistory } from 'vue-router'
import HomePage from '../views/HomePage.vue'
import LearningPage from '../views/LearningPage.vue'
import LoginPage from '../views/LoginPage.vue'
import RegisterPage from '../views/RegisterPage.vue'
import ResultsPage from '../views/ResultsPage.vue'
import SessionPage from '../views/SessionPage.vue'
import StatsPage from '../views/StatsPage.vue'
import ProgressPage from '../views/ProgressPage.vue'
import OnboardingPage from '../views/OnboardingPage.vue'

const routes = [
  { path: '/', name: 'Home', component: HomePage },
  { path: '/learn', name: 'Learn', component: LearningPage },
  { path: '/session/:id', name: 'Session', component: SessionPage },
  { path: '/results/:id', name: 'Results', component: ResultsPage },
  { path: '/login', name: 'Login', component: LoginPage },
  { path: '/register', name: 'Register', component: RegisterPage },
  { path: '/stats', name: 'Stats', component: StatsPage, meta: { requiresAuth: true } },
  { path: '/progress', name: 'Progress', component: ProgressPage, meta: { requiresAuth: true } },
  { path: '/onboarding', name: 'Onboarding', component: OnboardingPage, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, _from) => {
  const token = localStorage.getItem('token')
  const isLoggedIn = !!token

  if (to.meta.requiresAuth && !isLoggedIn) {
    return { name: 'Login' }
  }

  if ((to.name === 'Login' || to.name === 'Register') && isLoggedIn) {
    return { name: 'Home' }
  }
})

export default router
