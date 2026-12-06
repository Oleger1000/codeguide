import { computed, ref, watch } from 'vue'
import { defineStore } from 'pinia'

export type Theme = 'light' | 'dark'

const STORAGE_KEY = 'codeguide-theme'

function initialTheme(): Theme {
  if (typeof window === 'undefined') {
    return 'light'
  }

  const saved = window.localStorage.getItem(STORAGE_KEY)
  if (saved === 'light' || saved === 'dark') {
    return saved
  }

  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

export const useThemeStore = defineStore('theme', () => {
  const theme = ref<Theme>(initialTheme())
  const isDark = computed(() => theme.value === 'dark')

  function apply(value: Theme) {
    const root = document.documentElement
    root.classList.toggle('dark', value === 'dark')
    root.style.colorScheme = value
  }

  function setTheme(value: Theme) {
    theme.value = value
    window.localStorage.setItem(STORAGE_KEY, value)
  }

  function toggle() {
    setTheme(isDark.value ? 'light' : 'dark')
  }

  watch(theme, apply, { immediate: true })

  return { theme, isDark, setTheme, toggle }
})
