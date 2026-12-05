<script setup lang="ts">
import { ref } from 'vue'
import AppHeader from '@/components/AppHeader.vue'
import AppIcon from '@/components/AppIcon.vue'
import ChatPanel from '@/components/ChatPanel.vue'
import CodeEditor from '@/components/CodeEditor.vue'
import SettingsBar from '@/components/SettingsBar.vue'

const activeTab = ref<'code' | 'chat'>('code')
</script>

<template>
  <div class="flex h-dvh flex-col overflow-hidden bg-slate-50 text-slate-900">
    <AppHeader />
    <SettingsBar />

    <main
      class="mx-auto flex min-h-0 w-full max-w-[1600px] flex-1 flex-col gap-3 px-3 py-3 sm:px-5 sm:py-4"
    >
      <div
        class="grid shrink-0 grid-cols-2 gap-1 rounded-lg border border-slate-200 bg-white p-1 lg:hidden"
      >
        <button
          type="button"
          data-tab="code"
          class="inline-flex h-8 items-center justify-center gap-1.5 rounded-lg text-[12px] font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
          :class="
            activeTab === 'code'
              ? 'bg-slate-900 text-white shadow-sm'
              : 'text-slate-500 hover:bg-slate-50'
          "
          @click="activeTab = 'code'"
        >
          <AppIcon name="code" :size="14" />
          Код
        </button>
        <button
          type="button"
          data-tab="chat"
          class="inline-flex h-8 items-center justify-center gap-1.5 rounded-lg text-[12px] font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
          :class="
            activeTab === 'chat'
              ? 'bg-slate-900 text-white shadow-sm'
              : 'text-slate-500 hover:bg-slate-50'
          "
          @click="activeTab = 'chat'"
        >
          <AppIcon name="message" :size="14" />
          Чат
        </button>
      </div>

      <div class="grid min-h-0 min-w-0 flex-1 gap-3 sm:gap-4 lg:grid-cols-2">
        <CodeEditor :class="activeTab === 'code' ? 'flex' : 'hidden lg:flex'" />
        <ChatPanel :class="activeTab === 'chat' ? 'flex' : 'hidden lg:flex'" />
      </div>
    </main>
  </div>
</template>
