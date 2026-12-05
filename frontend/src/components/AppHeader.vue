<script setup lang="ts">
import AppIcon from './AppIcon.vue'
</script>

<template>
  <header class="shrink-0 border-b border-slate-200 bg-white">
    <div class="mx-auto flex h-16 max-w-[1600px] items-center gap-3 px-3 sm:px-5">
      <a
        href="/"
        class="flex min-w-0 items-center gap-2.5 rounded-xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2"
      >
        <span
          class="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-indigo-600 text-white shadow-sm"
        >
          <AppIcon name="code" :size="19" :stroke-width="2" />
        </span>
        <span class="min-w-0">
          <span class="block text-[15px] font-semibold leading-tight tracking-tight text-slate-900"
            >КодГид</span
          >
          <span class="hidden text-[11px] leading-tight text-slate-500 sm:block"
            >разбор кода по шагам</span
          >
        </span>
      </a>

      <div class="ml-auto flex shrink-0 items-center gap-1.5">
        <button
          type="button"
          class="inline-flex h-9 items-center gap-2 rounded-lg px-2.5 text-[12px] font-medium text-slate-600 transition hover:bg-slate-100 hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2"
        >
          <AppIcon name="history" :size="17" />
          <span class="hidden sm:inline">История</span>
        </button>
        <button
          type="button"
          class="inline-flex h-9 items-center gap-2 rounded-lg bg-slate-900 px-2.5 text-[12px] font-medium text-white shadow-sm transition hover:bg-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2"
        >
          <AppIcon name="plus" :size="16" />
          <span class="hidden sm:inline">Новый разбор</span>
        </button>
      </div>
    </div>
  </header>
</template>
