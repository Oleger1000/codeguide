<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import AppIcon from './AppIcon.vue'
import type { HistoryItem } from '@/data/mockHistory'

const props = defineProps<{
  open: boolean
  items: HistoryItem[]
  activeId: string | null
}>()

const emit = defineEmits<{
  close: []
  select: [item: HistoryItem]
  new: []
}>()

const closeButton = ref<HTMLButtonElement | null>(null)

const groups = computed(() => {
  const order = ['Сегодня', 'Вчера', 'Ранее'] as const
  return order
    .map((name) => ({
      name,
      items: props.items.filter((item) => item.group === name),
    }))
    .filter((group) => group.items.length > 0)
})

function messagesLabel(count: number) {
  const mod10 = count % 10
  const mod100 = count % 100
  if (mod10 === 1 && mod100 !== 11) {
    return `${count} сообщение`
  }
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) {
    return `${count} сообщения`
  }
  return `${count} сообщений`
}

function onKeydown(event: KeyboardEvent) {
  if (props.open && event.key === 'Escape') {
    emit('close')
  }
}

watch(
  () => props.open,
  async (open) => {
    if (open) {
      await nextTick()
      closeButton.value?.focus()
    }
  },
)

onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <Teleport to="body">
    <Transition name="history-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-40 bg-slate-950/40 dark:bg-slate-950/70"
        @click="emit('close')"
      />
    </Transition>

    <Transition name="history-slide">
      <aside
        v-if="open"
        class="fixed inset-y-0 left-0 z-50 flex w-[360px] max-w-[calc(100vw-2rem)] flex-col border-r border-slate-200 bg-white shadow-xl dark:border-slate-800 dark:bg-slate-900"
        role="dialog"
        aria-modal="true"
        aria-label="История разборов"
      >
        <header
          class="flex h-16 shrink-0 items-center gap-2.5 border-b border-slate-200 px-3 dark:border-slate-800 sm:px-4"
        >
          <span
            class="grid h-8 w-8 shrink-0 place-items-center text-indigo-600 dark:text-indigo-300"
          >
            <AppIcon name="history" :size="16" />
          </span>
          <div class="min-w-0">
            <h2 class="font-serif text-[15px] font-semibold text-slate-900 dark:text-slate-100">
              История
            </h2>
            <p class="text-[11px] text-slate-400 dark:text-slate-500">Сохранённые разборы</p>
          </div>
          <button
            ref="closeButton"
            type="button"
            aria-label="Закрыть историю"
            class="ml-auto grid h-8 w-8 shrink-0 place-items-center rounded-lg text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:hover:bg-slate-800 dark:hover:text-slate-200 dark:focus-visible:ring-offset-slate-900"
            @click="emit('close')"
          >
            <AppIcon name="x" :size="16" />
          </button>
        </header>

        <div class="min-h-0 flex-1 overflow-y-auto px-2 py-2">
          <template v-for="group in groups" :key="group.name">
            <p
              class="px-2 pb-1 pt-3 font-mono text-[9px] font-semibold uppercase tracking-[0.16em] text-slate-500 dark:text-slate-400"
            >
              {{ group.name }}
            </p>
            <button
              v-for="item in group.items"
              :key="item.id"
              type="button"
              class="flex w-full flex-col gap-1 rounded-lg px-2.5 py-2 text-left transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:focus-visible:ring-offset-slate-900"
              :class="
                activeId === item.id
                  ? 'bg-indigo-50 dark:bg-indigo-500/10'
                  : 'hover:bg-slate-50 dark:hover:bg-slate-800/60'
              "
              :aria-current="activeId === item.id ? 'true' : undefined"
              @click="emit('select', item)"
            >
              <span class="flex items-center gap-2">
                <span
                  class="min-w-0 flex-1 truncate text-[12.5px] font-medium"
                  :class="
                    activeId === item.id
                      ? 'text-indigo-900 dark:text-indigo-100'
                      : 'text-slate-800 dark:text-slate-200'
                  "
                >
                  {{ item.title }}
                </span>
                <AppIcon
                  v-if="activeId === item.id"
                  name="check"
                  :size="13"
                  class="shrink-0 text-indigo-600 dark:text-indigo-300"
                />
              </span>
              <span class="truncate text-[11px] text-slate-400 dark:text-slate-500">
                {{ item.subtitle ?? `${item.language}, ${item.level}, ${item.mode}` }}
              </span>
              <span
                class="flex items-center gap-1.5 text-[10px] text-slate-400 dark:text-slate-500"
              >
                <span>{{ item.updatedAt }}</span>
                <span v-if="item.messages">· {{ messagesLabel(item.messages) }}</span>
                <span
                  v-if="item.isDemo"
                  class="rounded border border-slate-200 px-1 py-px text-[9px] font-medium dark:border-slate-700"
                >
                  демо
                </span>
              </span>
            </button>
          </template>

          <p
            v-if="items.length === 0"
            class="px-2 py-8 text-center text-[12px] text-slate-400 dark:text-slate-500"
          >
            Здесь появятся ваши разборы.
          </p>
        </div>

        <footer class="shrink-0 border-t border-slate-200 p-3 dark:border-slate-800">
          <button
            type="button"
            class="inline-flex h-9 w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 px-3 text-[12px] font-semibold text-white transition hover:bg-indigo-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-slate-900"
            @click="emit('new')"
          >
            <AppIcon name="plus" :size="15" />
            Новый разбор
          </button>
          <p class="mt-2 text-center text-[10px] text-slate-400 dark:text-slate-500">
            {{
              items.length > 0 && items[0]?.isDemo
                ? 'Примеры истории. Новые разборы сохранятся на сервере.'
                : 'Диалоги хранятся на сервере 90 дней.'
            }}
          </p>
        </footer>
      </aside>
    </Transition>
  </Teleport>
</template>

<style scoped>
.history-fade-enter-active,
.history-fade-leave-active {
  transition: opacity 0.2s ease;
}

.history-fade-enter-from,
.history-fade-leave-to {
  opacity: 0;
}

.history-slide-enter-active,
.history-slide-leave-active {
  transition: transform 0.24s ease;
}

.history-slide-enter-from,
.history-slide-leave-to {
  transform: translateX(-100%);
}
</style>
