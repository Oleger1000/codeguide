<script setup lang="ts">
import { ref } from 'vue'
import AppIcon from './AppIcon.vue'

const levels = ['Школьник', 'Студент', 'Начинающий'] as const
const modes = ['Построчно', 'По блокам', 'Аналогия'] as const

const activeLevel = ref<(typeof levels)[number]>('Студент')
const activeMode = ref<(typeof modes)[number]>('По блокам')
const activeLanguage = ref('Python')
</script>

<template>
  <section class="shrink-0 border-b border-slate-200 bg-white">
    <div
      class="mx-auto flex max-w-[1600px] flex-wrap items-center gap-x-3 gap-y-2 px-3 py-2.5 sm:gap-x-4 sm:px-5 lg:flex-nowrap"
    >
      <div class="flex shrink-0 items-center gap-2">
        <span class="hidden text-[11px] font-medium text-slate-500 sm:inline">Язык</span>
        <div class="relative">
          <select
            v-model="activeLanguage"
            aria-label="Язык программирования"
            class="h-8 appearance-none rounded-lg border border-slate-200 bg-white pl-2.5 pr-7 text-[12px] font-medium text-slate-700 outline-none transition hover:border-slate-300 focus:border-indigo-400 focus:ring-2 focus:ring-indigo-100"
          >
            <option>Авто</option>
            <option>Python</option>
            <option>JavaScript</option>
            <option>TypeScript</option>
            <option>Java</option>
            <option>C++</option>
            <option>Go</option>
          </select>
          <AppIcon
            name="chevron-down"
            :size="13"
            class="pointer-events-none absolute right-2 top-1/2 -translate-y-1/2 text-slate-400"
          />
        </div>
      </div>

      <span class="hidden h-6 w-px shrink-0 bg-slate-200 lg:block" />

      <div class="flex shrink-0 items-center gap-2">
        <span class="hidden text-[11px] font-medium text-slate-500 sm:inline">Уровень</span>
        <div
          class="flex rounded-lg bg-slate-100 p-0.5"
          role="group"
          aria-label="Уровень подготовки"
        >
          <button
            v-for="level in levels"
            :key="level"
            type="button"
            :aria-pressed="activeLevel === level"
            class="h-7 rounded-md px-2 text-[11px] font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
            :class="
              activeLevel === level
                ? 'bg-white text-slate-900 shadow-sm'
                : 'text-slate-500 hover:text-slate-800'
            "
            @click="activeLevel = level"
          >
            {{ level }}
          </button>
        </div>
      </div>

      <span class="hidden h-6 w-px shrink-0 bg-slate-200 lg:block" />

      <div class="flex shrink-0 items-center gap-2">
        <span class="hidden text-[11px] font-medium text-slate-500 sm:inline">Режим</span>
        <div class="flex rounded-lg bg-slate-100 p-0.5" role="group" aria-label="Режим объяснения">
          <button
            v-for="mode in modes"
            :key="mode"
            type="button"
            :aria-pressed="activeMode === mode"
            class="h-7 rounded-md px-2 text-[11px] font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
            :class="
              activeMode === mode
                ? 'bg-white text-slate-900 shadow-sm'
                : 'text-slate-500 hover:text-slate-800'
            "
            @click="activeMode = mode"
          >
            {{ mode }}
          </button>
        </div>
      </div>
    </div>
  </section>
</template>
