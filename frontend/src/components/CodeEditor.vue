<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import AppIcon from './AppIcon.vue'
import {
  codeLines,
  sampleCode,
  sampleFileName,
  type CodeLine,
  type CodeToken,
  type CodeTone,
} from '@/data/mockCode'
import { useSettingsStore } from '@/stores/settings'

const props = defineProps<{
  busy: boolean
}>()

const emit = defineEmits<{
  'source-change': [payload: { code: string; filename: string | null; language: string }]
  explain: [payload: { code: string; filename: string | null; language: string }]
}>()

const settings = useSettingsStore()

const toneClasses: Record<CodeTone, string> = {
  plain: 'text-[#d6dae0]',
  keyword: 'text-[#9db8d6]',
  function: 'text-[#a6c6bf]',
  string: 'text-[#b0c6a8]',
  number: 'text-[#c9bfa8]',
  comment: 'text-[#767f8a] italic',
  operator: 'text-[#c3b6b6]',
  builtin: 'text-[#9fc0c9]',
  property: 'text-[#c3c9d1]',
}

const keywords = new Set([
  'def',
  'class',
  'return',
  'if',
  'elif',
  'else',
  'for',
  'while',
  'in',
  'not',
  'and',
  'or',
  'import',
  'from',
  'as',
  'try',
  'except',
  'finally',
  'with',
  'lambda',
  'pass',
  'break',
  'continue',
  'yield',
  'async',
  'await',
  'True',
  'False',
  'None',
  'const',
  'let',
  'var',
  'function',
  'new',
  'public',
  'private',
  'protected',
  'static',
  'void',
  'int',
  'float',
  'double',
  'String',
  'boolean',
  'struct',
  'package',
  'func',
  'go',
  'defer',
  'range',
  'switch',
  'case',
  'default',
  'throw',
  'catch',
])

const builtins = new Set([
  'print',
  'len',
  'round',
  'sum',
  'min',
  'max',
  'range',
  'str',
  'int',
  'list',
  'dict',
  'set',
])

const tokenPattern =
  /("""[\s\S]*?"""|'''[\s\S]*?'''|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|#.*$|\/\/.*$|\/\*[\s\S]*?\*\/|\b[A-Za-z_]\w*\b|\b\d+(?:\.\d+)?\b)/g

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

const code = ref(sampleCode)
const filename = ref<string | null>(sampleFileName)
const fileLanguage = ref('Python')
const editing = ref(false)
const fileInput = ref<HTMLInputElement | null>(null)
const fileError = ref<string | null>(null)

const isSample = computed(() => code.value === sampleCode)
const selectedLanguage = computed(() =>
  settings.language !== 'auto' ? settings.language : fileLanguage.value,
)

const displayLines = computed<CodeLine[]>(() => {
  if (isSample.value) {
    return codeLines
  }
  return code.value.split('\n').map((line, index) => ({
    number: index + 1,
    tokens: highlight(line),
  }))
})

const stats = computed(() => {
  const lines = code.value.length === 0 ? 0 : code.value.split('\n').length
  const size = new Blob([code.value]).size
  const kb = size < 1024 ? `${size} Б` : `${(size / 1024).toFixed(1).replace('.', ',')} КБ`
  return `${lines} ${plural(lines, 'строка', 'строки', 'строк')}, ${kb}`
})

const payload = computed(() => ({
  code: code.value,
  filename: filename.value,
  language: settings.language,
}))

function plural(count: number, one: string, few: string, many: string) {
  const mod10 = count % 10
  const mod100 = count % 100
  if (mod10 === 1 && mod100 !== 11) {
    return one
  }
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) {
    return few
  }
  return many
}

function toneFor(text: string): CodeTone {
  if (text.startsWith('#') || text.startsWith('//') || text.startsWith('/*')) {
    return 'comment'
  }
  if (text.startsWith('"') || text.startsWith("'")) {
    return 'string'
  }
  if (/^\d/.test(text)) {
    return 'number'
  }
  if (keywords.has(text)) {
    return 'keyword'
  }
  if (builtins.has(text)) {
    return 'builtin'
  }
  return 'plain'
}

function highlight(line: string): CodeToken[] {
  const tokens: CodeToken[] = []
  let last = 0
  for (const match of line.matchAll(tokenPattern)) {
    const index = match.index ?? 0
    if (index > last) {
      tokens.push({ text: line.slice(last, index) })
    }
    tokens.push({ text: match[0], tone: toneFor(match[0]) })
    last = index + match[0].length
  }
  if (last < line.length) {
    tokens.push({ text: line.slice(last) })
  }
  return tokens
}

function toneClass(tone: CodeTone = 'plain') {
  return toneClasses[tone]
}

function pickFile() {
  fileInput.value?.click()
}

async function onFile(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) {
    return
  }
  fileError.value = null
  if (file.size > 1024 * 1024) {
    fileError.value = 'Файл больше 1 МБ. Выберите фрагмент.'
    input.value = ''
    return
  }
  const text = await file.text()
  const extension = file.name.split('.').pop()?.toLowerCase() ?? ''
  code.value = text
  filename.value = file.name
  fileLanguage.value = languageByExtension[extension] ?? 'Неизвестный язык'
  editing.value = false
  input.value = ''
}

function clearCode() {
  code.value = ''
  filename.value = null
  editing.value = true
}

function toggleEditing() {
  editing.value = !editing.value
}

function explain() {
  if (!props.busy && code.value.trim()) {
    emit('explain', payload.value)
  }
}

function onEditorKeydown(event: KeyboardEvent) {
  if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
    event.preventDefault()
    explain()
  }
}

watch(
  payload,
  (value) => {
    emit('source-change', value)
  },
  { immediate: true },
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
        <AppIcon name="file" :size="16" />
      </span>
      <div class="min-w-0">
        <div class="flex items-center gap-2">
          <span class="truncate text-[13px] font-semibold text-slate-800 dark:text-slate-200">{{
            filename ?? 'Новый фрагмент'
          }}</span>
          <span
            class="rounded-[3px] border border-slate-200 px-1.5 py-0.5 font-mono text-[10px] font-medium text-slate-600 dark:border-slate-700 dark:text-slate-300"
          >
            {{ selectedLanguage }}
          </span>
        </div>
        <p class="text-[11px] text-slate-400 dark:text-slate-500">{{ stats }}</p>
      </div>

      <div class="ml-auto flex shrink-0 items-center gap-1">
        <input
          ref="fileInput"
          type="file"
          class="hidden"
          accept=".py,.js,.mjs,.cjs,.jsx,.ts,.tsx,.java,.cpp,.cc,.cxx,.h,.hpp,.go,.txt"
          @change="onFile"
        />
        <button
          type="button"
          class="inline-flex h-8 items-center gap-1.5 rounded-lg px-2 text-[11px] font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-100"
          @click="pickFile"
        >
          <AppIcon name="upload" :size="14" />
          <span class="hidden sm:inline">Файл</span>
        </button>
        <button
          type="button"
          :aria-label="editing ? 'Показать подсветку' : 'Редактировать код'"
          :aria-pressed="editing"
          class="grid h-8 w-8 place-items-center rounded-lg transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:hover:bg-slate-800 dark:hover:text-slate-200"
          :class="
            editing
              ? 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200'
              : 'text-slate-400 dark:text-slate-500'
          "
          @click="toggleEditing"
        >
          <AppIcon :name="editing ? 'check' : 'pencil'" :size="14" />
        </button>
        <button
          type="button"
          aria-label="Очистить редактор"
          class="grid h-8 w-8 place-items-center rounded-lg text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:text-slate-500 dark:hover:bg-slate-800 dark:hover:text-slate-200"
          @click="clearCode"
        >
          <AppIcon name="trash" :size="14" />
        </button>
      </div>
    </header>

    <p
      v-if="fileError"
      class="shrink-0 border-b border-rose-200 bg-rose-50 px-3 py-1.5 text-[11px] text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300"
    >
      {{ fileError }}
    </p>

    <div class="relative min-h-0 flex-1 bg-[#15181d]">
      <textarea
        v-if="editing"
        v-model="code"
        spellcheck="false"
        aria-label="Код для разбора"
        class="code-scroll absolute inset-0 h-full w-full resize-none border-0 bg-[#15181d] px-4 py-3 font-mono text-[12.5px] leading-6 text-[#d6dae0] outline-none placeholder:text-[#7f8791]"
        placeholder="Вставьте код на Python, JavaScript, TypeScript, Java, C++ или Go…"
        @keydown="onEditorKeydown"
      />

      <div v-else-if="code.length === 0" class="grid h-full place-items-center px-6 text-center">
        <div>
          <p class="text-[12.5px] text-[#98a0aa]">Код пока пуст.</p>
          <button
            type="button"
            class="mt-2 text-[12px] font-medium text-indigo-300 hover:text-indigo-200"
            @click="editing = true"
          >
            Вставить код
          </button>
        </div>
      </div>

      <div v-else class="code-scroll h-full overflow-auto">
        <div class="w-max min-w-full py-3 font-mono text-[12.5px] leading-6">
          <div
            v-for="line in displayLines"
            :key="line.number"
            class="flex w-max min-w-full transition-colors"
            :class="{
              'bg-indigo-400/10': line.ref,
              'bg-white/[0.06]': line.active,
            }"
          >
            <span
              class="sticky left-0 z-10 w-11 shrink-0 select-none border-r border-white/10 bg-[#15181d] pr-3 text-right text-[11px] tabular-nums"
              :class="line.ref ? 'text-indigo-300' : 'text-[#8b939d]'"
            >
              {{ line.number }}
            </span>
            <code class="whitespace-pre px-4">
              <span
                v-for="(token, index) in line.tokens"
                :key="index"
                :class="toneClass(token.tone)"
                >{{ token.text }}</span
              >
            </code>
          </div>
        </div>
      </div>
    </div>

    <div
      class="flex shrink-0 items-center gap-2 border-t border-white/10 bg-[#15181d] px-3 py-1.5 text-[11px] text-[#98a0aa]"
    >
      <span>{{ selectedLanguage }}, UTF-8</span>
      <span class="ml-auto hidden items-center gap-1.5 sm:flex">
        <span class="h-2.5 w-2.5 rounded-[2px] bg-indigo-400" />
        {{ isSample ? 'Строки 5–8 и 10–14 связаны с ответом' : 'Разметка строк появится в ответе' }}
      </span>
    </div>

    <footer
      class="flex shrink-0 items-center gap-2 border-t border-slate-200 px-3 py-2.5 dark:border-slate-800 sm:px-4"
    >
      <p class="hidden text-[11px] text-slate-400 dark:text-slate-500 sm:block">
        Ctrl + Enter: объяснить
      </p>
      <div class="ml-auto flex w-full items-center justify-end gap-2 sm:w-auto">
        <button
          type="button"
          :disabled="busy || code.trim().length === 0"
          class="inline-flex h-9 items-center justify-center gap-2 rounded-lg bg-slate-900 px-4 text-[12px] font-semibold text-white transition hover:bg-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 dark:bg-slate-100 dark:text-slate-900 dark:hover:bg-white dark:focus-visible:ring-offset-slate-900"
          @click="explain"
        >
          <AppIcon name="arrow-right" :size="15" />
          {{ busy ? 'Разбираю…' : 'Объяснить' }}
        </button>
      </div>
    </footer>
  </section>
</template>

<style scoped>
.code-scroll {
  scrollbar-width: thin;
  scrollbar-color: #2b3138 transparent;
}

.code-scroll::-webkit-scrollbar {
  width: 10px;
  height: 10px;
}

.code-scroll::-webkit-scrollbar-track {
  background: transparent;
}

.code-scroll::-webkit-scrollbar-thumb {
  background-color: #2b3138;
  border: 3px solid #15181d;
  border-radius: 9999px;
}

.code-scroll::-webkit-scrollbar-thumb:hover {
  background-color: #3d454f;
}
</style>
