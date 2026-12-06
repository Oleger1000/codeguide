import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import {
  ApiError,
  createDialogue,
  createQuiz,
  createSnippet,
  getDialogue,
  getHealth,
  listDialogues,
  sendFeedback,
  streamMessage,
  type ApiMessage,
  type DialogueDetail,
  type DialogueSummary,
} from '@/api/client'
import { demoMessages } from '@/data/mockChat'
import { mockHistory, type HistoryItem } from '@/data/mockHistory'
import { levelLabel, modeLabel, type Level, type Mode } from '@/stores/settings'
import type { ChatMessage, QuizItem } from '@/types/chat'

export interface SourcePayload {
  code: string
  filename: string | null
  language: string
}

export interface AnalysisSettings {
  level: Level
  mode: Mode
}

const months = ['янв', 'фев', 'мар', 'апр', 'мая', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек']

const languageNames: Record<string, string> = {
  python: 'Python',
  javascript: 'JavaScript',
  typescript: 'TypeScript',
  java: 'Java',
  cpp: 'C++',
  go: 'Go',
}

const languageByExtension: Record<string, string> = {
  py: 'Python',
  js: 'JavaScript',
  mjs: 'JavaScript',
  cjs: 'JavaScript',
  jsx: 'JavaScript',
  ts: 'TypeScript',
  tsx: 'TypeScript',
  java: 'Java',
  cpp: 'C++',
  cc: 'C++',
  cxx: 'C++',
  h: 'C++',
  hpp: 'C++',
  go: 'Go',
}

function sourceLanguageLabel(source: SourcePayload) {
  if (source.language !== 'auto') {
    return languageNames[source.language] ?? source.language
  }
  const extension = source.filename?.split('.').pop()?.toLowerCase()
  return extension ? (languageByExtension[extension] ?? 'Авто') : 'Авто'
}

function dayKey(date: Date) {
  return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}`
}

function groupFor(date: Date): HistoryItem['group'] {
  const now = new Date()
  if (dayKey(date) === dayKey(now)) {
    return 'Сегодня'
  }
  const yesterday = new Date(now)
  yesterday.setDate(now.getDate() - 1)
  if (dayKey(date) === dayKey(yesterday)) {
    return 'Вчера'
  }
  return 'Ранее'
}

function formatDate(iso: string) {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) {
    return ''
  }
  const time = `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
  const group = groupFor(date)
  if (group === 'Сегодня') {
    return `сегодня, ${time}`
  }
  if (group === 'Вчера') {
    return `вчера, ${time}`
  }
  return `${date.getDate()} ${months[date.getMonth()]}, ${time}`
}

function toChatMessage(message: ApiMessage): ChatMessage {
  return {
    id: message.id,
    role: message.role,
    content: message.content,
    createdAt: message.created_at,
    lineRefs: message.line_refs,
    sources: message.sources,
    rating: message.rating,
  }
}

function localId() {
  return `local-${Date.now()}-${Math.random().toString(16).slice(2, 8)}`
}

export const useChatStore = defineStore('chat', () => {
  const apiAvailable = ref<boolean | null>(null)
  const dialogues = ref<DialogueSummary[]>([])
  const activeId = ref<string | null>(null)
  const activeDetail = ref<DialogueDetail | null>(null)
  const messages = ref<ChatMessage[]>(demoMessages.map((message) => ({ ...message })))
  const mode = ref<'demo' | 'live'>('demo')
  const demoTitle = ref('Разбор grades.py')
  const demoId = ref<string | null>('grades')
  const demoSubtitle = ref('Python, студент, по блокам')
  const loading = ref(false)
  const sending = ref(false)
  const error = ref<string | null>(null)

  const isDemo = computed(() => mode.value === 'demo')
  const messageCount = computed(() => messages.value.length)
  const activeHistoryId = computed(() => activeId.value ?? demoId.value)
  const title = computed(() => activeDetail.value?.title ?? demoTitle.value)
  const subtitle = computed(() => {
    if (activeDetail.value) {
      return `${levelLabel(activeDetail.value.level)}, ${modeLabel(activeDetail.value.mode).toLowerCase()}`
    }
    return demoSubtitle.value
  })

  const historyItems = computed<HistoryItem[]>(() => {
    if (dialogues.value.length === 0) {
      return mockHistory.map((item) => ({ ...item, isDemo: true }))
    }
    return dialogues.value.map((dialogue) => {
      const date = new Date(dialogue.updated_at)
      return {
        id: dialogue.id,
        title: dialogue.title,
        subtitle: 'Сохранённый диалог',
        updatedAt: formatDate(dialogue.updated_at),
        group: Number.isNaN(date.getTime()) ? 'Ранее' : groupFor(date),
        isDemo: false,
      }
    })
  })

  async function init() {
    try {
      await getHealth()
      apiAvailable.value = true
      await loadDialogues()
    } catch {
      apiAvailable.value = false
    }
  }

  async function loadDialogues() {
    try {
      const response = await listDialogues()
      dialogues.value = response.items
      apiAvailable.value = true
    } catch {
      apiAvailable.value = false
    }
  }

  function openDemo(item: HistoryItem) {
    mode.value = 'demo'
    activeId.value = null
    activeDetail.value = null
    demoId.value = item.id
    demoTitle.value = item.title
    demoSubtitle.value = [item.language, item.level?.toLowerCase(), item.mode?.toLowerCase()]
      .filter(Boolean)
      .join(', ')
    messages.value = demoMessages.map((message) => ({ ...message }))
    error.value = null
  }

  async function openDialogue(id: string) {
    loading.value = true
    error.value = null
    try {
      const detail = await getDialogue(id)
      activeDetail.value = detail
      activeId.value = detail.id
      messages.value = detail.messages.map(toChatMessage)
      if (detail.quiz?.length) {
        messages.value.push({
          id: localId(),
          role: 'assistant',
          content: 'Проверочные вопросы по этому фрагменту.',
          createdAt: detail.updated_at,
          quiz: detail.quiz,
        })
      }
      mode.value = 'live'
    } catch (cause) {
      error.value = cause instanceof ApiError ? cause.message : 'Не удалось открыть диалог.'
    } finally {
      loading.value = false
    }
  }

  async function ensureDialogue(source: SourcePayload, settings: AnalysisSettings) {
    if (activeId.value) {
      return activeId.value
    }

    const snippet = await createSnippet({
      content: source.code,
      language: source.language,
      filename: source.filename,
    })
    const dialogue = await createDialogue({
      snippet_id: snippet.id,
      level: settings.level,
      mode: settings.mode,
    })
    activeId.value = dialogue.id
    activeDetail.value = null
    mode.value = 'live'
    demoId.value = null
    demoSubtitle.value = `${sourceLanguageLabel(source)}, ${levelLabel(settings.level).toLowerCase()}, ${modeLabel(settings.mode).toLowerCase()}`
    messages.value = []
    await loadDialogues()
    return dialogue.id
  }

  async function runStream(dialogueId: string, content: string) {
    messages.value.push({
      id: localId(),
      role: 'user',
      content,
      createdAt: new Date().toISOString(),
    })
    messages.value.push({
      id: localId(),
      role: 'assistant',
      content: '',
      pending: true,
    })

    const assistant = messages.value[messages.value.length - 1]
    if (!assistant) {
      return
    }

    let streamError: string | null = null

    await streamMessage(dialogueId, content, {
      onMeta: (meta) => {
        assistant.id = meta.message_id
      },
      onDelta: (text) => {
        assistant.content += text
      },
      onLineRefs: (ranges) => {
        assistant.lineRefs = ranges
      },
      onSources: (sources) => {
        assistant.sources = sources
      },
      onDone: () => {
        assistant.pending = false
      },
      onError: (payload) => {
        streamError = payload.message
        assistant.pending = false
      },
    })

    if (streamError) {
      error.value = streamError
      if (!assistant.content) {
        messages.value = messages.value.filter((message) => message !== assistant)
      }
    }
  }

  async function startAnalysis(source: SourcePayload, settings: AnalysisSettings) {
    if (sending.value) {
      return
    }
    sending.value = true
    error.value = null
    activeId.value = null
    activeDetail.value = null
    demoId.value = null
    messages.value = []
    try {
      const dialogueId = await ensureDialogue(source, settings)
      await runStream(dialogueId, 'Объясни этот код по шагам.')
      await loadDialogues()
    } catch (cause) {
      error.value =
        cause instanceof ApiError ? cause.message : 'Не удалось получить разбор. Проверьте API.'
    } finally {
      sending.value = false
    }
  }

  async function send(text: string, source: SourcePayload, settings: AnalysisSettings) {
    const content = text.trim()
    if (!content || sending.value) {
      return
    }
    sending.value = true
    error.value = null
    try {
      const dialogueId = await ensureDialogue(source, settings)
      await runStream(dialogueId, content)
      await loadDialogues()
    } catch (cause) {
      error.value = cause instanceof ApiError ? cause.message : 'Не удалось отправить сообщение.'
    } finally {
      sending.value = false
    }
  }

  async function rate(messageId: string, rating: 1 | -1) {
    try {
      await sendFeedback(messageId, rating)
      const message = messages.value.find((item) => item.id === messageId)
      if (message) {
        message.rating = rating
      }
    } catch (cause) {
      error.value = cause instanceof ApiError ? cause.message : 'Не удалось сохранить оценку.'
    }
  }

  async function requestQuiz(source: SourcePayload, settings: AnalysisSettings) {
    if (sending.value) {
      return
    }
    sending.value = true
    error.value = null
    try {
      const dialogueId = await ensureDialogue(source, settings)
      const response = await createQuiz(dialogueId)
      messages.value.push({
        id: localId(),
        role: 'assistant',
        content: 'Проверочные вопросы по этому фрагменту.',
        quiz: response.items as QuizItem[],
      })
    } catch (cause) {
      error.value = cause instanceof ApiError ? cause.message : 'Не удалось получить вопросы.'
    } finally {
      sending.value = false
    }
  }

  function newAnalysis() {
    mode.value = 'demo'
    activeId.value = null
    activeDetail.value = null
    demoId.value = 'grades'
    demoTitle.value = 'Разбор grades.py'
    demoSubtitle.value = 'Python, студент, по блокам'
    messages.value = demoMessages.map((message) => ({ ...message }))
    error.value = null
  }

  return {
    apiAvailable,
    dialogues,
    activeId,
    activeDetail,
    messages,
    mode,
    isDemo,
    messageCount,
    activeHistoryId,
    title,
    subtitle,
    historyItems,
    loading,
    sending,
    error,
    init,
    loadDialogues,
    openDemo,
    openDialogue,
    startAnalysis,
    send,
    rate,
    requestQuiz,
    newAnalysis,
  }
})
