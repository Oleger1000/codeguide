export interface LineRange {
  start: number
  end: number
}

export interface Source {
  title: string
  url: string
  chunk_id: string
}

export interface QuizItem {
  id: string
  question: string
  options: string[]
  answer_index: number
  explanation: string
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  createdAt?: string
  lineRefs?: LineRange[]
  sources?: Source[]
  summary?: string
  steps?: { range: string; text: string }[]
  terms?: string[]
  quiz?: QuizItem[]
  rating?: 1 | -1 | null
  pending?: boolean
}
