import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

export const languages = [
  { label: 'Авто', value: 'auto' },
  { label: 'Python', value: 'python' },
  { label: 'JavaScript', value: 'javascript' },
  { label: 'TypeScript', value: 'typescript' },
  { label: 'Java', value: 'java' },
  { label: 'C++', value: 'cpp' },
  { label: 'Go', value: 'go' },
] as const

export const levels = [
  { label: 'Школьник', value: 'school' },
  { label: 'Студент', value: 'student' },
  { label: 'Начинающий', value: 'beginner' },
] as const

export const modes = [
  { label: 'Построчно', value: 'lines' },
  { label: 'По блокам', value: 'blocks' },
  { label: 'Аналогия', value: 'analogy' },
] as const

export type Level = (typeof levels)[number]['value']
export type Mode = (typeof modes)[number]['value']

export function levelLabel(value: string) {
  return levels.find((item) => item.value === value)?.label ?? value
}

export function modeLabel(value: string) {
  return modes.find((item) => item.value === value)?.label ?? value
}

export const useSettingsStore = defineStore('settings', () => {
  const language = ref('auto')
  const level = ref<Level>('student')
  const mode = ref<Mode>('blocks')

  const levelText = computed(() => levelLabel(level.value))
  const modeText = computed(() => modeLabel(mode.value))

  return { language, level, mode, levelText, modeText }
})
