<script setup lang="ts">
import AppIcon from './AppIcon.vue'
import {
  codeLines,
  sampleFileName,
  sampleLanguage,
  sampleStats,
  type CodeTone,
} from '@/data/mockCode'

const toneClasses: Record<CodeTone, string> = {
  plain: 'text-slate-200',
  keyword: 'text-violet-300',
  function: 'text-sky-300',
  string: 'text-emerald-300',
  number: 'text-amber-300',
  comment: 'text-slate-500 italic',
  operator: 'text-fuchsia-300',
  builtin: 'text-cyan-300',
  property: 'text-blue-300',
}

function toneClass(tone: CodeTone = 'plain') {
  return toneClasses[tone]
}
</script>

<template>
  <section
    class="min-h-0 min-w-0 flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm"
  >
    <header class="flex shrink-0 items-center gap-2 border-b border-slate-200 px-3 py-2.5 sm:px-4">
      <span class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-slate-100 text-slate-500">
        <AppIcon name="file" :size="16" />
      </span>
      <div class="min-w-0">
        <div class="flex items-center gap-2">
          <span class="truncate text-[13px] font-semibold text-slate-800">{{
            sampleFileName
          }}</span>
          <span
            class="rounded-md bg-indigo-50 px-1.5 py-0.5 text-[10px] font-semibold text-indigo-600"
          >
            {{ sampleLanguage }}
          </span>
        </div>
        <p class="text-[11px] text-slate-400">{{ sampleStats }}</p>
      </div>

      <div class="ml-auto flex shrink-0 items-center gap-1">
        <button
          type="button"
          class="inline-flex h-8 items-center gap-1.5 rounded-lg px-2 text-[11px] font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
        >
          <AppIcon name="upload" :size="14" />
          <span class="hidden sm:inline">Файл</span>
        </button>
        <button
          type="button"
          aria-label="Очистить редактор"
          class="grid h-8 w-8 place-items-center rounded-lg text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
        >
          <AppIcon name="trash" :size="14" />
        </button>
      </div>
    </header>

    <div class="code-scroll min-h-0 flex-1 overflow-auto bg-[#0b1220]">
      <div class="w-max min-w-full py-3 font-mono text-[12.5px] leading-6">
        <div
          v-for="line in codeLines"
          :key="line.number"
          class="flex min-w-full w-max transition-colors"
          :class="{
            'bg-indigo-400/10': line.ref,
            'bg-white/[0.06]': line.active,
          }"
        >
          <span
            class="sticky left-0 z-10 w-11 shrink-0 select-none border-r border-white/5 bg-[#0b1220] pr-3 text-right text-[11px] tabular-nums"
            :class="line.ref ? 'text-indigo-300' : 'text-slate-600'"
          >
            {{ line.number }}
          </span>
          <code class="whitespace-pre px-4">
            <span v-for="(token, index) in line.tokens" :key="index" :class="toneClass(token.tone)">
              {{ token.text }}
            </span>
          </code>
        </div>
      </div>
    </div>

    <div
      class="flex shrink-0 items-center gap-2 border-t border-white/5 bg-[#0b1220] px-3 py-1.5 text-[11px] text-slate-400"
    >
      <span>{{ sampleLanguage }} 3.13, UTF-8</span>
      <span class="ml-auto hidden items-center gap-1.5 sm:flex">
        <span class="h-2.5 w-2.5 rounded-[2px] bg-indigo-400" />
        Строки 5–8 и 10–14 связаны с ответом
      </span>
    </div>

    <footer class="flex shrink-0 items-center gap-2 border-t border-slate-200 px-3 py-2.5 sm:px-4">
      <p class="hidden text-[11px] text-slate-400 sm:block">Ctrl + Enter: объяснить</p>
      <div class="ml-auto flex w-full items-center justify-end gap-2 sm:w-auto">
        <button
          type="button"
          class="inline-flex h-9 items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 text-[12px] font-semibold text-white shadow-sm transition hover:bg-indigo-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2"
        >
          <AppIcon name="arrow-right" :size="15" />
          Объяснить
        </button>
      </div>
    </footer>
  </section>
</template>

<style scoped>
.code-scroll {
  scrollbar-width: thin;
  scrollbar-color: #334155 transparent;
}

.code-scroll::-webkit-scrollbar {
  width: 10px;
  height: 10px;
}

.code-scroll::-webkit-scrollbar-track {
  background: transparent;
}

.code-scroll::-webkit-scrollbar-thumb {
  background-color: #334155;
  border: 3px solid #0b1220;
  border-radius: 9999px;
}

.code-scroll::-webkit-scrollbar-thumb:hover {
  background-color: #475569;
}
</style>
