<script setup lang="ts">
import { onMounted, ref } from 'vue'
import AppHeader from '@/components/AppHeader.vue'
import AppIcon from '@/components/AppIcon.vue'
import ChatPanel from '@/components/ChatPanel.vue'
import CodeEditor from '@/components/CodeEditor.vue'
import HistoryDrawer from '@/components/HistoryDrawer.vue'
import SettingsBar from '@/components/SettingsBar.vue'
import { sampleCode, sampleFileName } from '@/data/mockCode'
import type { HistoryItem } from '@/data/mockHistory'
import { useChatStore } from '@/stores/chat'
import { useSettingsStore } from '@/stores/settings'

const activeTab = ref<'code' | 'chat'>('code')
const historyOpen = ref(false)

const chat = useChatStore()
const settings = useSettingsStore()

const source = ref<{ code: string; filename: string | null; language: string }>({
  code: sampleCode,
  filename: sampleFileName,
  language: settings.language,
})

onMounted(() => {
  void chat.init()
})

function onSourceChange(payload: { code: string; filename: string | null; language: string }) {
  source.value = payload
}

function analysisSettings() {
  return { level: settings.level, mode: settings.mode }
}

function explain() {
  activeTab.value = 'chat'
  void chat.startAnalysis(source.value, analysisSettings())
}

function send(text: string) {
  activeTab.value = 'chat'
  void chat.send(text, source.value, analysisSettings())
}

function requestQuiz() {
  activeTab.value = 'chat'
  void chat.requestQuiz(source.value, analysisSettings())
}

function selectDialogue(item: HistoryItem) {
  historyOpen.value = false
  activeTab.value = 'chat'
  if (item.isDemo) {
    chat.openDemo(item)
    return
  }
  void chat.openDialogue(item.id)
}

function newAnalysis() {
  chat.newAnalysis()
  historyOpen.value = false
  activeTab.value = 'code'
}
</script>

<template>
  <div
    class="flex h-dvh flex-col overflow-hidden bg-slate-100 text-slate-900 dark:bg-slate-950 dark:text-slate-100"
  >
    <AppHeader @open-history="historyOpen = true" @new-analysis="newAnalysis" />
    <SettingsBar :api-available="chat.apiAvailable" />

    <main
      class="mx-auto flex min-h-0 w-full max-w-[1600px] flex-1 flex-col gap-3 px-3 py-3 sm:px-5 sm:py-4"
    >
      <div
        class="grid shrink-0 grid-cols-2 gap-1 rounded-lg border border-slate-200 bg-white p-1 dark:border-slate-800 dark:bg-slate-900 lg:hidden"
      >
        <button
          type="button"
          data-tab="code"
          class="inline-flex h-8 items-center justify-center gap-1.5 rounded-lg text-[12px] font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:focus-visible:ring-offset-slate-900"
          :class="
            activeTab === 'code'
              ? 'bg-slate-900 text-white shadow-sm dark:bg-slate-100 dark:text-slate-900'
              : 'text-slate-500 hover:bg-slate-50 dark:text-slate-300 dark:hover:bg-slate-800'
          "
          @click="activeTab = 'code'"
        >
          <AppIcon name="code" :size="14" />
          Код
        </button>
        <button
          type="button"
          data-tab="chat"
          class="inline-flex h-8 items-center justify-center gap-1.5 rounded-lg text-[12px] font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:focus-visible:ring-offset-slate-900"
          :class="
            activeTab === 'chat'
              ? 'bg-slate-900 text-white shadow-sm dark:bg-slate-100 dark:text-slate-900'
              : 'text-slate-500 hover:bg-slate-50 dark:text-slate-300 dark:hover:bg-slate-800'
          "
          @click="activeTab = 'chat'"
        >
          <AppIcon name="message" :size="14" />
          Чат
        </button>
      </div>

      <div class="grid min-h-0 min-w-0 flex-1 gap-3 sm:gap-4 lg:grid-cols-2">
        <CodeEditor
          :class="activeTab === 'code' ? 'flex' : 'hidden lg:flex'"
          :busy="chat.sending"
          @explain="explain"
          @source-change="onSourceChange"
        />
        <ChatPanel
          :class="activeTab === 'chat' ? 'flex' : 'hidden lg:flex'"
          :title="chat.title"
          :subtitle="chat.subtitle"
          :messages="chat.messages"
          :sending="chat.sending"
          :is-demo="chat.isDemo"
          :error="chat.error"
          :dialogue-id="chat.activeId"
          @send="send"
          @rate="chat.rate"
          @quiz="requestQuiz"
        />
      </div>
    </main>

    <HistoryDrawer
      :open="historyOpen"
      :items="chat.historyItems"
      :active-id="chat.activeHistoryId"
      @close="historyOpen = false"
      @select="selectDialogue"
      @new="newAnalysis"
    />
  </div>
</template>
