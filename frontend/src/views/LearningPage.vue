<template>
  <AppLayout>
    <div class="mb-8">
      <p class="text-xs tracking-widest uppercase mb-3" style="color: var(--accent)">
        Learn the method
      </p>
      <h1 class="text-3xl sm:text-4xl font-bold mb-2" style="color: var(--text)">
        Mental mathematics, step by step
      </h1>
      <p class="text-sm max-w-2xl" style="color: var(--text-muted)">
        Learn a strategy, understand why it works, see it demonstrated, then practise with fresh
        questions.
      </p>
    </div>

    <div v-if="loading" class="py-16 text-center text-sm" style="color: var(--text-muted)">
      Loading the curriculum…
    </div>
    <div v-else-if="error" class="py-12 text-center text-sm" style="color: var(--error)">
      {{ error }}
    </div>
    <div v-else-if="curriculum">
      <div class="flex gap-2 overflow-x-auto pb-3 mb-6">
        <button
          v-for="topic in curriculum.topics"
          :key="topic.id"
          @click="selectTopic(topic.id)"
          class="shrink-0 px-3 py-2 rounded-lg text-xs font-semibold transition-colors"
          :style="{
            color: selectedTopicId === topic.id ? 'var(--accent)' : 'var(--text-muted)',
            background: selectedTopicId === topic.id ? 'var(--accent-dim)' : 'var(--surface)',
            border: `1px solid ${selectedTopicId === topic.id ? 'var(--accent)' : 'var(--border)'}`,
          }"
        >
          {{ topic.title }}
        </button>
      </div>

      <div class="grid gap-5 md:grid-cols-[220px_minmax(0,1fr)]">
        <aside class="space-y-2">
          <p class="text-xs tracking-wider uppercase mb-3" style="color: var(--text-muted)">
            Techniques
          </p>
          <button
            v-for="technique in selectedTopicTechniques"
            :key="technique.id"
            @click="selectedTechniqueId = technique.id"
            class="w-full text-left p-3 rounded-lg transition-colors"
            :style="{
              background:
                selectedTechniqueId === technique.id ? 'var(--accent-dim)' : 'var(--surface)',
              border: `1px solid ${selectedTechniqueId === technique.id ? 'var(--accent)' : 'var(--border)'}`,
            }"
          >
            <span class="block text-sm font-semibold" style="color: var(--text)">
              {{ technique.title }}
            </span>
            <span class="block text-xs mt-1 capitalize" style="color: var(--text-muted)">
              {{ technique.difficulty }}
              <span v-if="!technique.generator_id"> · lesson</span>
            </span>
          </button>
          <p
            v-if="selectedTopicTechniques.length === 0"
            class="text-xs leading-relaxed p-3 rounded-lg"
            style="background: var(--surface); color: var(--text-muted)"
          >
            More lessons for this topic are being developed.
          </p>
        </aside>

        <article
          v-if="selectedTechnique"
          class="rounded-xl p-4 sm:p-6 space-y-7 min-w-0"
          style="background: var(--surface); border: 1px solid var(--border)"
        >
          <div>
            <p class="text-xs tracking-wider uppercase mb-2" style="color: var(--accent)">
              {{ topicTitle }}
            </p>
            <h2 class="text-2xl font-bold mb-3" style="color: var(--text)">
              {{ selectedTechnique.title }}
            </h2>
            <p class="text-sm leading-relaxed" style="color: var(--text-muted)">
              {{ selectedTechnique.summary }}
            </p>
            <p class="text-sm mt-4" style="color: var(--text)">
              <strong>Learning objective:</strong> {{ selectedTechnique.objective }}
            </p>
          </div>

          <section>
            <h3 class="text-xs tracking-wider uppercase mb-3" style="color: var(--accent)">
              How to use the technique
            </h3>
            <ol class="space-y-3">
              <li
                v-for="(step, index) in selectedTechnique.lesson"
                :key="`${selectedTechnique.id}-lesson-${index}`"
                class="flex gap-3 text-sm leading-relaxed"
                style="color: var(--text)"
              >
                <span
                  class="w-6 h-6 shrink-0 rounded-full flex items-center justify-center text-xs font-bold"
                  style="background: var(--surface-2); color: var(--accent)"
                >
                  {{ index + 1 }}
                </span>
                <span class="pt-0.5">{{ step }}</span>
              </li>
            </ol>
          </section>

          <section class="rounded-lg p-4" style="background: var(--surface-2)">
            <h3 class="text-xs tracking-wider uppercase mb-2" style="color: var(--accent)">
              Why it works
            </h3>
            <p class="text-sm leading-relaxed" style="color: var(--text)">
              {{ selectedTechnique.why_it_works }}
            </p>
          </section>

          <section>
            <h3 class="text-xs tracking-wider uppercase mb-3" style="color: var(--accent)">
              Worked examples
            </h3>
            <div
              v-for="(example, index) in selectedTechnique.worked_examples"
              :key="`${selectedTechnique.id}-example-${index}`"
              class="rounded-lg p-4 mb-3"
              style="border: 1px solid var(--border)"
            >
              <p
                class="text-lg font-bold mb-3"
                style="font-family: 'DM Mono', monospace; color: var(--text)"
              >
                {{ example.question }}
              </p>
              <ol class="space-y-2 mb-3">
                <li
                  v-for="(step, stepIndex) in example.steps"
                  :key="stepIndex"
                  class="text-sm leading-relaxed"
                  style="color: var(--text-muted)"
                >
                  {{ stepIndex + 1 }}. {{ step }}
                </li>
              </ol>
              <p class="text-sm font-semibold" style="color: var(--accent)">
                Answer: {{ example.answer.toLocaleString() }}
              </p>
            </div>
          </section>

          <section v-if="selectedTechnique.common_mistakes?.length">
            <h3 class="text-xs tracking-wider uppercase mb-2" style="color: var(--accent)">
              Watch out for
            </h3>
            <ul class="space-y-2">
              <li
                v-for="(mistake, index) in selectedTechnique.common_mistakes"
                :key="index"
                class="text-sm leading-relaxed"
                style="color: var(--text-muted)"
              >
                • {{ mistake }}
              </li>
            </ul>
          </section>

          <section v-if="selectedTechnique.prerequisites?.length">
            <p class="text-xs" style="color: var(--text-muted)">
              Suggested prior techniques:
              {{ prerequisiteTitles.join(', ') || 'See the earlier lessons in this topic.' }}
            </p>
          </section>

          <div v-if="authStore.isLoggedIn" class="flex flex-wrap items-center gap-3">
            <button
              @click="markLessonComplete"
              :disabled="savingCompletion || completedTechniqueIds.includes(selectedTechnique.id)"
              class="px-4 py-2.5 rounded-lg text-xs font-semibold disabled:opacity-50"
              style="border: 1px solid var(--border); color: var(--text)"
            >
              {{ completedTechniqueIds.includes(selectedTechnique.id) ? 'Lesson completed ✓' : savingCompletion ? 'Saving…' : 'Mark lesson complete' }}
            </button>
            <span v-if="completionMessage" class="text-xs" style="color: var(--accent)">{{ completionMessage }}</span>
          </div>
          <p v-if="practiceError" class="text-xs" style="color: var(--error)">
            {{ practiceError }}
          </p>
          <button
            v-if="selectedTechnique.generator_id"
            @click="startPractice"
            :disabled="startingPractice"
            class="w-full py-3 rounded-lg text-sm font-semibold transition-opacity"
            style="background: var(--accent); color: #07110f"
          >
            {{ startingPractice ? 'Preparing practice…' : 'Practise this technique →' }}
          </button>
          <p v-else class="text-xs" style="color: var(--text-muted)">
            This lesson is currently for learning and review; a dedicated practice generator is not
            available yet.
          </p>
        </article>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/components/AppLayout.vue'
import { getCurriculum } from '@/services/curriculumService'
import { completeLesson, getProgress } from '@/services/progressService'
import { useAuthStore } from '@/stores/authStore'
import { useSessionStore } from '@/stores/sessionStore'

const router = useRouter()
const sessionStore = useSessionStore()
const authStore = useAuthStore()
const curriculum = ref(null)
const loading = ref(true)
const error = ref(null)
const selectedTopicId = ref(null)
const selectedTechniqueId = ref(null)
const startingPractice = ref(false)
const practiceError = ref(null)
const completedTechniqueIds = ref([])
const savingCompletion = ref(false)
const completionMessage = ref('')

const selectedTopicTechniques = computed(() =>
  curriculum.value?.techniques.filter((item) => item.topic_id === selectedTopicId.value) || [],
)
const selectedTechnique = computed(
  () => selectedTopicTechniques.value.find((item) => item.id === selectedTechniqueId.value) || null,
)
const topicTitle = computed(
  () => curriculum.value?.topics.find((topic) => topic.id === selectedTopicId.value)?.title || '',
)
const prerequisiteTitles = computed(() => {
  const ids = selectedTechnique.value?.prerequisites || []
  return ids
    .map((id) => curriculum.value?.techniques.find((technique) => technique.id === id)?.title)
    .filter(Boolean)
})

function selectTopic(topicId) {
  selectedTopicId.value = topicId
  selectedTechniqueId.value =
    curriculum.value?.techniques.find((technique) => technique.topic_id === topicId)?.id || null
}

watch(selectedTopicId, () => {
  if (!selectedTopicTechniques.value.some((item) => item.id === selectedTechniqueId.value)) {
    selectedTechniqueId.value = selectedTopicTechniques.value[0]?.id || null
  }
})

async function markLessonComplete() {
  if (!authStore.isLoggedIn || !selectedTechnique.value || savingCompletion.value) return
  savingCompletion.value = true
  completionMessage.value = ''
  try {
    await completeLesson(selectedTechnique.value.id)
    if (!completedTechniqueIds.value.includes(selectedTechnique.value.id)) completedTechniqueIds.value.push(selectedTechnique.value.id)
    completionMessage.value = 'Saved to your learning progress.'
  } catch { completionMessage.value = 'Could not save completion. Please try again.' }
  finally { savingCompletion.value = false }
}

async function startPractice() {
  if (!selectedTechnique.value?.generator_id || startingPractice.value) return
  startingPractice.value = true
  practiceError.value = null
  try {
    const config = { techniques: [selectedTechnique.value.id], duration: 120 }
    sessionStore.pendingConfig = config
    const session = await sessionStore.startSession(config, true)
    await router.push({ name: 'Session', params: { id: session.id } })
  } catch {
    practiceError.value = 'Practice could not be started. Please try again.'
  } finally {
    startingPractice.value = false
  }
}

onMounted(async () => {
  try {
    curriculum.value = await getCurriculum()
    if (authStore.isLoggedIn) {
      try {
        const progress = await getProgress()
        completedTechniqueIds.value = progress.completed_technique_ids || []
      } catch { /* lesson browsing remains available if progress cannot load */ }
    }
    const firstTopic = curriculum.value.topics[0]
    if (firstTopic) selectTopic(firstTopic.id)
  } catch {
    error.value = 'The curriculum could not be loaded. Please try again later.'
  } finally {
    loading.value = false
  }
})
</script>
