<script setup lang="ts">
import AppIcon from './AppIcon.vue'
import { languages, levels, modes, useSettingsStore } from '@/stores/settings'

defineProps<{
  apiAvailable: boolean | null
}>()

const settings = useSettingsStore()
</script>

<template>
  <section
    class="shrink-0 border-b border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900"
  >
    <div
      class="mx-auto flex max-w-[1600px] flex-wrap items-center gap-x-3 gap-y-2 px-3 py-2.5 sm:gap-x-4 sm:px-5 lg:flex-nowrap"
    >
      <div class="flex shrink-0 items-center gap-2">
        <span
          class="hidden font-mono text-[9px] font-medium uppercase tracking-[0.14em] text-slate-500 dark:text-slate-400 sm:inline"
          >Язык</span
        >
        <div class="relative">
          <select
            v-model="settings.language"
            aria-label="Язык программирования"
            class="h-8 appearance-none rounded-lg border border-slate-200 bg-white pl-2.5 pr-7 text-[12px] font-medium text-slate-700 outline-none transition hover:border-slate-300 focus:border-indigo-400 focus:ring-2 focus:ring-indigo-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:border-slate-600 dark:focus:border-indigo-500/60 dark:focus:ring-indigo-500/20"
          >
            <option v-for="language in languages" :key="language.value" :value="language.value">
              {{ language.label }}
            </option>
          </select>
          <AppIcon
            name="chevron-down"
            :size="13"
            class="pointer-events-none absolute right-2 top-1/2 -translate-y-1/2 text-slate-400 dark:text-slate-500"
          />
        </div>
      </div>

      <span class="hidden h-6 w-px shrink-0 bg-slate-200 dark:bg-slate-800 lg:block" />

      <div class="flex shrink-0 items-center gap-2">
        <span
          class="hidden font-mono text-[9px] font-medium uppercase tracking-[0.14em] text-slate-500 dark:text-slate-400 sm:inline"
          >Уровень</span
        >
        <div
          class="flex rounded-lg bg-slate-100 p-0.5 dark:bg-slate-800"
          role="group"
          aria-label="Уровень подготовки"
        >
          <button
            v-for="level in levels"
            :key="level.value"
            type="button"
            :aria-pressed="settings.level === level.value"
            class="h-7 rounded-md px-2 text-[11px] font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:focus-visible:ring-offset-slate-900"
            :class="
              settings.level === level.value
                ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-700 dark:text-slate-100'
                : 'text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200'
            "
            @click="settings.level = level.value"
          >
            {{ level.label }}
          </button>
        </div>
      </div>

      <span class="hidden h-6 w-px shrink-0 bg-slate-200 dark:bg-slate-800 lg:block" />

      <div class="flex shrink-0 items-center gap-2">
        <span
          class="hidden font-mono text-[9px] font-medium uppercase tracking-[0.14em] text-slate-500 dark:text-slate-400 sm:inline"
          >Режим</span
        >
        <div
          class="flex rounded-lg bg-slate-100 p-0.5 dark:bg-slate-800"
          role="group"
          aria-label="Режим объяснения"
        >
          <button
            v-for="mode in modes"
            :key="mode.value"
            type="button"
            :aria-pressed="settings.mode === mode.value"
            class="h-7 rounded-md px-2 text-[11px] font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:focus-visible:ring-offset-slate-900"
            :class="
              settings.mode === mode.value
                ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-700 dark:text-slate-100'
                : 'text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200'
            "
            @click="settings.mode = mode.value"
          >
            {{ mode.label }}
          </button>
        </div>
      </div>

      <div
        class="ml-auto hidden shrink-0 items-center gap-1.5 font-mono text-[9px] uppercase tracking-[0.12em] text-slate-500 dark:text-slate-400 lg:flex"
      >
        <span
          class="h-1.5 w-1.5 rounded-[1px]"
          :class="apiAvailable ? 'bg-emerald-500' : 'bg-slate-300 dark:bg-slate-600'"
        />
        {{ apiAvailable ? 'API подключён' : 'Демо-режим' }}
      </div>
    </div>
  </section>
</template>
