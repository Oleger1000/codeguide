export interface HistoryItem {
  id: string
  title: string
  subtitle?: string
  fileName?: string
  language?: string
  level?: string
  mode?: string
  messages?: number
  updatedAt: string
  group: 'Сегодня' | 'Вчера' | 'Ранее'
  isDemo?: boolean
}

export const mockHistory: HistoryItem[] = [
  {
    id: 'grades',
    title: 'Разбор grades.py',
    fileName: 'grades.py',
    language: 'Python',
    level: 'Студент',
    mode: 'По блокам',
    messages: 3,
    updatedAt: 'сегодня, 14:32',
    group: 'Сегодня',
  },
  {
    id: 'checkout',
    title: 'Разбор checkout.js',
    fileName: 'checkout.js',
    language: 'JavaScript',
    level: 'Начинающий',
    mode: 'Построчно',
    messages: 5,
    updatedAt: 'сегодня, 11:05',
    group: 'Сегодня',
  },
  {
    id: 'user-service',
    title: 'Разбор UserService.java',
    fileName: 'UserService.java',
    language: 'Java',
    level: 'Студент',
    mode: 'Аналогия',
    messages: 2,
    updatedAt: 'вчера, 18:40',
    group: 'Вчера',
  },
  {
    id: 'main-go',
    title: 'Разбор main.go',
    fileName: 'main.go',
    language: 'Go',
    level: 'Начинающий',
    mode: 'По блокам',
    messages: 7,
    updatedAt: 'вчера, 16:12',
    group: 'Вчера',
  },
  {
    id: 'parser',
    title: 'Разбор parser.cpp',
    fileName: 'parser.cpp',
    language: 'C++',
    level: 'Студент',
    mode: 'Построчно',
    messages: 4,
    updatedAt: '2 дек, 09:27',
    group: 'Ранее',
  },
  {
    id: 'auth',
    title: 'Разбор useAuth.ts',
    fileName: 'useAuth.ts',
    language: 'TypeScript',
    level: 'Начинающий',
    mode: 'Аналогия',
    messages: 6,
    updatedAt: '1 дек, 20:15',
    group: 'Ранее',
  },
]
