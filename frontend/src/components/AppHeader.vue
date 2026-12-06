<script setup lang="ts">
import AppIcon from './AppIcon.vue'
import { useThemeStore } from '@/stores/theme'

defineEmits<{
  openHistory: []
  newAnalysis: []
}>()

const theme = useThemeStore()
</script>

<template>
  <header
    class="shrink-0 border-b border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900"
  >
    <div class="mx-auto flex h-16 max-w-[1600px] items-center gap-3 px-3 sm:px-5">
      <a
        href="/"
        class="flex min-w-0 items-center gap-2.5 rounded-lg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-slate-900"
      >
        <span
          class="grid h-9 w-9 shrink-0 place-items-center rounded-[5px] bg-indigo-700 text-white ring-1 ring-inset ring-black/10"
        >
          <AppIcon name="code" :size="19" :stroke-width="2" />
        </span>
        <span class="min-w-0">
          <span
            class="block font-serif text-[17px] font-semibold leading-tight tracking-tight text-slate-900 dark:text-slate-100"
            >КодГид</span
          >
          <span
            class="hidden font-mono text-[9px] uppercase leading-tight tracking-[0.16em] text-slate-500 sm:block dark:text-slate-400"
            >разбор кода по шагам</span
          >
        </span>
      </a>

      <div class="ml-auto flex shrink-0 items-center gap-1.5">
        <button
          type="button"
          :aria-label="theme.isDark ? 'Включить светлую тему' : 'Включить тёмную тему'"
          :aria-pressed="theme.isDark"
          :title="theme.isDark ? 'Светлая тема' : 'Тёмная тема'"
          class="grid h-9 w-9 place-items-center rounded-lg text-slate-500 transition hover:bg-slate-100 hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-100 dark:focus-visible:ring-offset-slate-900"
          @click="theme.toggle()"
        >
          <AppIcon :name="theme.isDark ? 'sun' : 'moon'" :size="17" />
        </button>
        <button
          type="button"
          class="inline-flex h-9 items-center gap-2 rounded-lg px-2.5 text-[12px] font-medium text-slate-600 transition hover:bg-slate-100 hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-slate-100 dark:focus-visible:ring-offset-slate-900"
          @click="$emit('openHistory')"
        >
          <AppIcon name="history" :size="17" />
          <span class="hidden sm:inline">История</span>
        </button>
        <button
          type="button"
          class="inline-flex h-9 items-center gap-2 rounded-lg bg-slate-900 px-2.5 text-[12px] font-medium text-white shadow-sm transition hover:bg-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 dark:bg-slate-100 dark:text-slate-900 dark:hover:bg-white dark:focus-visible:ring-offset-slate-900"
          @click="$emit('newAnalysis')"
        >
          <AppIcon name="plus" :size="16" />
          <span class="hidden sm:inline">Новый разбор</span>
        </button>
      </div>
    </div>
  </header>
</template>
