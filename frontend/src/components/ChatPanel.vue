<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import AppIcon from './AppIcon.vue'
import { fetchDialogueMarkdown, getGlossary, type GlossaryEntry } from '@/api/client'
import type { ChatMessage, QuizItem } from '@/types/chat'

const props = defineProps<{
  title: string
  subtitle: string
  messages: ChatMessage[]
  sending: boolean
  isDemo: boolean
  error: string | null
  dialogueId?: string | null
}>()

const emit = defineEmits<{
  send: [text: string]
  rate: [messageId: string, rating: 1 | -1]
  quiz: []
}>()

const draft = ref('')
const scrollBox = ref<HTMLElement | null>(null)
const glossary = ref<GlossaryEntry | null>(null)
const glossaryTerm = ref<string | null>(null)
const glossaryError = ref<string | null>(null)
const copiedId = ref<string | null>(null)
const answers = ref<Record<string, number>>({})

const countLabel = computed(() => {
  const count = props.messages.length
  const mod10 = count % 10
  const mod100 = count % 100
  if (mod10 === 1 && mod100 !== 11) {
    return `${count} сообщение`
  }
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) {
    return `${count} сообщения`
  }
  return `${count} сообщений`
})

const canSend = computed(() => draft.value.trim().length > 0 && !props.sending)

function paragraphs(content: string) {
  return content.split(/\n{2,}/).filter((part) => part.trim().length > 0)
}

function timeLabel(iso?: string) {
  if (!iso) {
    return 'только что'
  }
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) {
    return 'только что'
  }
  return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

function isRateable(id: string) {
  return !id.startsWith('demo-') && !id.startsWith('local-')
}

function rangeLabel(range: { start: number; end: number }) {
  return range.start === range.end ? `${range.start}` : `${range.start}–${range.end}`
}

function submit() {
  if (!canSend.value) {
    return
  }
  const text = draft.value
  draft.value = ''
  emit('send', text)
}

function quick(text: string) {
  if (!props.sending) {
    emit('send', text)
  }
}

function onKeydown(event: KeyboardEvent) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    submit()
  }
}

async function showGlossary(term: string) {
  if (glossaryTerm.value === term && glossary.value) {
    glossaryTerm.value = null
    glossary.value = null
    return
  }
  glossaryTerm.value = term
  glossaryError.value = null
  glossary.value = null
  try {
    glossary.value = await getGlossary(term)
  } catch {
    glossaryError.value = 'Не удалось загрузить определение.'
  }
}

async function copyMessage(message: ChatMessage) {
  try {
    await navigator.clipboard.writeText(message.content)
    copiedId.value = message.id
    window.setTimeout(() => {
      if (copiedId.value === message.id) {
        copiedId.value = null
      }
    }, 1500)
  } catch {
    copiedId.value = null
  }
}

function downloadMarkdown(content: string, filename: string) {
  const blob = new Blob([content], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}

async function exportChat() {
  const safeTitle = props.title.replace(/[\\/:*?"<>|]/g, '-')
  const id = props.dialogueId
  if (id) {
    try {
      downloadMarkdown(await fetchDialogueMarkdown(id), `${safeTitle}.md`)
      return
    } catch {
      // Сервер недоступен: соберём Markdown на клиенте, чтобы демо работало офлайн.
    }
  }
  const body = props.messages
    .map((message) => `**${message.role === 'user' ? 'Вы' : 'КодГид'}:**\n\n${message.content}`)
    .join('\n\n')
  downloadMarkdown(`# ${props.title}\n\n${body}\n`, `${safeTitle}.md`)
}

function answerKey(messageId: string, quizId: string) {
  return `${messageId}:${quizId}`
}

function chooseAnswer(message: ChatMessage, item: QuizItem, index: number) {
  const key = answerKey(message.id, item.id)
  if (answers.value[key] !== undefined) {
    return
  }
  answers.value[key] = index
}

async function scrollToBottom(smooth = false) {
  await nextTick()
  scrollBox.value?.scrollTo({
    top: scrollBox.value.scrollHeight,
    behavior: smooth ? 'smooth' : 'auto',
  })
}

watch(
  () => props.messages.length,
  () => {
    void scrollToBottom(true)
  },
)

watch(
  () => props.messages.at(-1)?.content.length ?? 0,
  () => {
    void scrollToBottom()
  },
)
</script>

<template>
  <section
    class="min-h-0 min-w-0 flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900"
  >
    <header
      class="flex shrink-0 items-center gap-2 border-b border-slate-200 px-3 py-2.5 dark:border-slate-800 sm:px-4"
    >
      <span class="grid h-8 w-8 shrink-0 place-items-center text-slate-500 dark:text-slate-400">
        <AppIcon name="message" :size="16" />
      </span>
      <div class="min-w-0">
        <div class="flex items-center gap-2">
          <h2 class="truncate text-[13px] font-semibold text-slate-800 dark:text-slate-200">
            {{ title }}
          </h2>
          <span
            class="shrink-0 rounded-md bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium text-slate-500 dark:bg-slate-800 dark:text-slate-400"
          >
            {{ countLabel }}
          </span>
          <span
            v-if="isDemo"
            class="hidden shrink-0 rounded-md border border-slate-200 px-1.5 py-0.5 text-[10px] font-medium text-slate-400 dark:border-slate-700 dark:text-slate-500 sm:inline"
          >
            демо
          </span>
        </div>
        <p class="truncate text-[11px] text-slate-400 dark:text-slate-500">{{ subtitle }}</p>
      </div>

      <button
        type="button"
        class="ml-auto inline-flex h-8 shrink-0 items-center gap-1.5 rounded-lg px-2 text-[11px] font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-100"
        @click="exportChat"
      >
        <AppIcon name="download" :size="14" />
        <span class="hidden sm:inline">Экспорт</span>
      </button>
    </header>

    <div
      ref="scrollBox"
      data-chat-scroll
      class="min-h-0 flex-1 overflow-y-auto bg-slate-50/70 dark:bg-slate-950/40"
    >
      <div class="mx-auto flex w-full max-w-3xl flex-col gap-5 px-3 py-4 sm:px-5 sm:py-5">
        <div
          v-if="error"
          class="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-[12px] text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300"
          role="alert"
        >
          {{ error }}
        </div>

        <p
          v-if="messages.length === 0 && !sending"
          class="py-10 text-center text-[12px] text-slate-400 dark:text-slate-500"
        >
          Задайте вопрос о коде — ответ появится здесь.
        </p>

        <article
          v-for="message in messages"
          :key="message.id"
          :class="
            message.role === 'user' ? 'flex justify-end gap-2.5 sm:gap-3' : 'flex gap-2.5 sm:gap-3'
          "
        >
          <template v-if="message.role === 'assistant'">
            <div
              class="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-md bg-slate-900 text-white dark:bg-slate-700"
            >
              <AppIcon name="code" :size="15" />
            </div>

            <div class="min-w-0 flex-1">
              <div class="mb-1.5 flex items-baseline gap-2">
                <span class="text-[13px] font-semibold text-slate-900 dark:text-slate-100"
                  >КодГид</span
                >
                <span class="text-[10px] text-slate-400 dark:text-slate-500">{{
                  timeLabel(message.createdAt)
                }}</span>
              </div>

              <p
                v-if="message.pending && !message.content"
                class="text-[13px] leading-6 text-slate-500 dark:text-slate-400"
              >
                Готовлю ответ…
              </p>

              <p
                v-for="(paragraph, index) in paragraphs(message.content)"
                :key="index"
                class="text-[13px] leading-6 text-slate-700 dark:text-slate-300"
                :class="index > 0 ? 'mt-2' : ''"
              >
                {{ paragraph }}
              </p>
              <span
                v-if="message.pending && message.content"
                class="inline-block h-4 w-[2px] translate-y-0.5 bg-indigo-500"
                aria-hidden="true"
              />

              <div
                v-if="message.summary"
                class="mt-3 rounded-lg border border-slate-200 border-l-2 border-l-indigo-500 bg-slate-50 p-3 dark:border-slate-800 dark:border-l-indigo-400 dark:bg-slate-800/40"
              >
                <div
                  class="flex items-center gap-1.5 text-[11px] font-semibold text-slate-700 dark:text-slate-200"
                >
                  <AppIcon
                    name="circle-check"
                    :size="12"
                    class="text-indigo-600 dark:text-indigo-400"
                  />
                  Коротко
                </div>
                <p class="mt-1 text-[12.5px] leading-5 text-slate-600 dark:text-slate-300">
                  {{ message.summary }}
                </p>
              </div>

              <div v-if="message.steps?.length" class="mt-4">
                <h3 class="text-[11px] font-semibold text-slate-500 dark:text-slate-400">
                  Как это работает
                </h3>
                <div
                  class="mt-2 divide-y divide-slate-100 overflow-hidden rounded-lg border border-slate-200 bg-white dark:divide-slate-800 dark:border-slate-800 dark:bg-slate-900"
                >
                  <div v-for="step in message.steps" :key="step.range" class="flex gap-2.5 p-2.5">
                    <span
                      class="mt-0.5 inline-flex h-6 shrink-0 items-center rounded-md border border-slate-200 bg-slate-50 px-1.5 font-mono text-[10px] font-semibold text-slate-600 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
                    >
                      {{ step.range }}
                    </span>
                    <p class="text-[12.5px] leading-5 text-slate-600 dark:text-slate-400">
                      {{ step.text }}
                    </p>
                  </div>
                </div>
              </div>

              <div
                v-if="message.lineRefs?.length"
                class="mt-2 flex flex-wrap items-center gap-1.5 text-[11px] text-slate-400 dark:text-slate-500"
              >
                <span>Связанные строки:</span>
                <span
                  v-for="range in message.lineRefs"
                  :key="`${range.start}-${range.end}`"
                  class="rounded border border-indigo-100 bg-indigo-50 px-1.5 py-0.5 font-mono text-[10px] font-semibold text-indigo-700 dark:border-indigo-500/30 dark:bg-indigo-500/10 dark:text-indigo-300"
                >
                  {{ rangeLabel(range) }}
                </span>
              </div>

              <div v-if="message.terms?.length" class="mt-3">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="mr-0.5 text-[11px] font-semibold text-slate-500 dark:text-slate-400"
                    >Термины</span
                  >
                  <button
                    v-for="term in message.terms"
                    :key="term"
                    type="button"
                    class="inline-flex h-6 items-center rounded-md border border-slate-200 bg-white px-1.5 font-mono text-[10px] font-medium text-slate-600 transition hover:border-slate-300 hover:bg-slate-50 hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300 dark:hover:border-slate-600 dark:hover:bg-slate-800 dark:hover:text-slate-100"
                    :class="
                      glossaryTerm === term ? 'border-indigo-300 dark:border-indigo-500/50' : ''
                    "
                    :aria-expanded="glossaryTerm === term"
                    @click="showGlossary(term)"
                  >
                    {{ term }}
                  </button>
                </div>
                <div
                  v-if="glossary && glossaryTerm"
                  class="mt-2 rounded-lg border border-slate-200 bg-white p-2.5 text-[12px] leading-5 text-slate-600 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300"
                >
                  <p>{{ glossary.definition }}</p>
                  <a
                    :href="glossary.source.url"
                    target="_blank"
                    rel="noreferrer"
                    class="mt-1.5 inline-flex items-center gap-1 text-[11px] font-medium text-indigo-600 hover:underline dark:text-indigo-300"
                  >
                    {{ glossary.source.title }}
                    <AppIcon name="external" :size="11" />
                  </a>
                </div>
                <p
                  v-else-if="glossaryError && glossaryTerm"
                  class="mt-2 text-[11px] text-slate-400 dark:text-slate-500"
                >
                  {{ glossaryError }}
                </p>
              </div>

              <a
                v-if="message.sources?.length"
                :href="message.sources[0]?.url"
                target="_blank"
                rel="noreferrer"
                class="mt-3 flex w-full items-center gap-2 rounded-lg border border-slate-200 bg-white p-2.5 text-left transition hover:border-slate-300 hover:bg-slate-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-slate-700 dark:hover:bg-slate-800"
              >
                <span
                  class="grid h-6 w-6 shrink-0 place-items-center rounded-md bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400"
                >
                  <AppIcon name="book" :size="13" />
                </span>
                <span class="min-w-0 flex-1">
                  <span class="block text-[11px] font-semibold text-slate-500 dark:text-slate-400"
                    >Источник</span
                  >
                  <span class="block truncate text-[12px] text-slate-600 dark:text-slate-300">
                    {{ message.sources[0]?.title }}
                  </span>
                </span>
                <AppIcon
                  name="external"
                  :size="13"
                  class="shrink-0 text-slate-400 dark:text-slate-500"
                />
              </a>

              <div v-if="message.quiz?.length" class="mt-3 space-y-3">
                <div
                  v-for="item in message.quiz"
                  :key="item.id"
                  class="rounded-lg border border-slate-200 bg-white p-3 dark:border-slate-800 dark:bg-slate-900"
                >
                  <p class="text-[12.5px] font-medium leading-5 text-slate-800 dark:text-slate-200">
                    {{ item.question }}
                  </p>
                  <div class="mt-2 space-y-1">
                    <button
                      v-for="(option, index) in item.options"
                      :key="index"
                      type="button"
                      class="flex w-full items-start gap-2 rounded-md border px-2 py-1.5 text-left text-[12px] leading-5 transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
                      :class="
                        answers[answerKey(message.id, item.id)] === undefined
                          ? 'border-slate-200 text-slate-600 hover:border-slate-300 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300 dark:hover:border-slate-600 dark:hover:bg-slate-800'
                          : index === item.answer_index
                            ? 'border-emerald-300 bg-emerald-50 text-emerald-800 dark:border-emerald-500/40 dark:bg-emerald-500/10 dark:text-emerald-300'
                            : answers[answerKey(message.id, item.id)] === index
                              ? 'border-rose-300 bg-rose-50 text-rose-800 dark:border-rose-500/40 dark:bg-rose-500/10 dark:text-rose-300'
                              : 'border-slate-200 text-slate-400 dark:border-slate-800 dark:text-slate-500'
                      "
                      @click="chooseAnswer(message, item, index)"
                    >
                      <span class="font-mono text-[10px]">{{ index + 1 }}</span>
                      <span>{{ option }}</span>
                    </button>
                  </div>
                  <p
                    v-if="answers[answerKey(message.id, item.id)] !== undefined"
                    class="mt-2 text-[11px] leading-5 text-slate-500 dark:text-slate-400"
                  >
                    {{ item.explanation }}
                  </p>
                </div>
              </div>

              <div class="mt-2 flex items-center gap-1">
                <template v-if="isRateable(message.id)">
                  <span class="mr-1 text-[10px] text-slate-400 dark:text-slate-500">Полезно?</span>
                  <button
                    type="button"
                    aria-label="Ответ полезен"
                    :aria-pressed="message.rating === 1"
                    class="grid h-7 w-7 place-items-center rounded-md transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:hover:bg-slate-800 dark:hover:text-slate-200"
                    :class="
                      message.rating === 1
                        ? 'text-indigo-600 dark:text-indigo-300'
                        : 'text-slate-400 dark:text-slate-500'
                    "
                    @click="emit('rate', message.id, 1)"
                  >
                    <AppIcon name="thumbs-up" :size="13" />
                  </button>
                  <button
                    type="button"
                    aria-label="Ответ не полезен"
                    :aria-pressed="message.rating === -1"
                    class="grid h-7 w-7 place-items-center rounded-md transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:hover:bg-slate-800 dark:hover:text-slate-200"
                    :class="
                      message.rating === -1
                        ? 'text-indigo-600 dark:text-indigo-300'
                        : 'text-slate-400 dark:text-slate-500'
                    "
                    @click="emit('rate', message.id, -1)"
                  >
                    <AppIcon name="thumbs-down" :size="13" />
                  </button>
                </template>
                <button
                  type="button"
                  aria-label="Скопировать ответ"
                  class="grid h-7 w-7 place-items-center rounded-md text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:text-slate-500 dark:hover:bg-slate-800 dark:hover:text-slate-200"
                  @click="copyMessage(message)"
                >
                  <AppIcon :name="copiedId === message.id ? 'check' : 'copy'" :size="13" />
                </button>
              </div>
            </div>
          </template>

          <template v-else>
            <div class="min-w-0 max-w-[88%]">
              <div class="mb-1.5 flex items-baseline justify-end gap-2">
                <span class="text-[10px] text-slate-400 dark:text-slate-500">{{
                  timeLabel(message.createdAt)
                }}</span>
                <span class="text-[13px] font-semibold text-slate-900 dark:text-slate-100">Вы</span>
              </div>
              <div
                class="whitespace-pre-wrap rounded-xl rounded-tr-md bg-slate-900 px-3.5 py-2.5 text-[13px] leading-6 text-white dark:bg-slate-700"
              >
                {{ message.content }}
              </div>
            </div>
            <div
              class="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-slate-200 text-[11px] font-semibold text-slate-600 dark:bg-slate-700 dark:text-slate-200"
            >
              Вы
            </div>
          </template>
        </article>

        <p class="pb-1 text-center text-[10px] text-slate-400 dark:text-slate-500">
          КодГид может ошибаться. Проверяйте важные выводы.
        </p>
      </div>
    </div>

    <footer
      class="shrink-0 border-t border-slate-200 bg-white p-3 dark:border-slate-800 dark:bg-slate-900 sm:p-4"
    >
      <div
        class="rounded-xl border border-slate-200 bg-white p-2 shadow-sm transition focus-within:border-indigo-300 focus-within:ring-2 focus-within:ring-indigo-100 dark:border-slate-700 dark:bg-slate-900 dark:focus-within:border-indigo-500/60 dark:focus-within:ring-indigo-500/20"
      >
        <textarea
          v-model="draft"
          rows="2"
          :maxlength="4000"
          class="block w-full resize-none border-0 bg-transparent px-2 pt-1 text-[13px] leading-5 text-slate-800 outline-none placeholder:text-slate-400 dark:text-slate-100 dark:placeholder:text-slate-500"
          placeholder="Спросите о коде: «почему здесь цикл?», «объясни проще»…"
          @keydown="onKeydown"
        />
        <div
          class="mt-1 flex items-center gap-1.5 border-t border-slate-100 px-1 pt-2 dark:border-slate-800"
        >
          <button
            type="button"
            class="inline-flex h-7 shrink-0 items-center gap-1 whitespace-nowrap rounded-lg border border-slate-200 bg-slate-50 px-2 text-[11px] font-medium text-slate-600 transition hover:border-slate-300 hover:bg-white hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 disabled:opacity-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:border-slate-600 dark:hover:bg-slate-700 dark:hover:text-slate-100"
            :disabled="sending"
            @click="quick('Объясни проще.')"
          >
            <AppIcon name="arrow-down" :size="12" />
            Проще
          </button>
          <button
            type="button"
            class="inline-flex h-7 shrink-0 items-center gap-1 whitespace-nowrap rounded-lg border border-slate-200 bg-slate-50 px-2 text-[11px] font-medium text-slate-600 transition hover:border-slate-300 hover:bg-white hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 disabled:opacity-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:border-slate-600 dark:hover:bg-slate-700 dark:hover:text-slate-100"
            :disabled="sending"
            @click="emit('quiz')"
          >
            <AppIcon name="question" :size="12" />
            Проверить меня
          </button>
          <div class="ml-auto flex shrink-0 items-center gap-2">
            <span
              class="hidden text-[10px] tabular-nums text-slate-400 dark:text-slate-500 sm:inline"
              >{{ draft.length }} / 4000</span
            >
            <button
              type="button"
              aria-label="Отправить сообщение"
              :disabled="!canSend"
              class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-slate-900 text-white transition hover:bg-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40 dark:bg-slate-100 dark:text-slate-900 dark:hover:bg-white dark:focus-visible:ring-offset-slate-900"
              @click="submit"
            >
              <AppIcon name="send" :size="15" />
            </button>
          </div>
        </div>
      </div>
      <p class="mt-1.5 hidden text-center text-[10px] text-slate-400 dark:text-slate-500 sm:block">
        Enter: отправить. Shift + Enter: новая строка
      </p>
    </footer>
  </section>
</template>
