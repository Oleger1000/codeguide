import type { LineRange, QuizItem, Source } from '@/types/chat'

const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1').replace(
  /\/$/,
  '',
)

export interface HealthResponse {
  status: string
  version: string
  providers: { name: string; status: string }[]
}

export interface SnippetResponse {
  id: string
  language: string
  blocks: { start_line: number; end_line: number; kind: string; name?: string }[]
}

export interface DialogueSummary {
  id: string
  title: string
  status: string
  updated_at: string
}

export interface ApiMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  line_refs: LineRange[]
  sources: Source[]
  rating: 1 | -1 | null
  created_at: string
}

export interface DialogueDetail {
  id: string
  snippet_id: string
  title: string
  level: 'school' | 'student' | 'beginner'
  mode: 'lines' | 'blocks' | 'analogy'
  status: string
  messages: ApiMessage[]
  quiz: QuizItem[]
  created_at: string
  updated_at: string
}

export interface GlossaryEntry {
  term: string
  definition: string
  source: { title: string; url: string }
}

export class ApiError extends Error {
  code: string

  constructor(message: string, code = 'HTTP_ERROR') {
    super(message)
    this.name = 'ApiError'
    this.code = code
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: 'include',
    ...init,
    headers: {
      ...(init.body ? { 'Content-Type': 'application/json' } : {}),
      ...init.headers,
    },
  })

  if (!response.ok) {
    let message = 'Не удалось выполнить запрос.'
    let code = `HTTP_${response.status}`
    try {
      const payload = (await response.json()) as { code?: string; message?: string }
      message = payload.message ?? message
      code = payload.code ?? code
    } catch {
      // Ответ без JSON: оставляем текст по умолчанию.
    }
    throw new ApiError(message, code)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}

export function getHealth() {
  return request<HealthResponse>('/health')
}

export function createSnippet(payload: {
  content: string
  language?: string
  filename?: string | null
}) {
  return request<SnippetResponse>('/snippets', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function createDialogue(payload: {
  snippet_id: string
  level?: 'school' | 'student' | 'beginner'
  mode?: 'lines' | 'blocks' | 'analogy'
}) {
  return request<DialogueSummary>('/dialogues', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function listDialogues() {
  return request<{ items: DialogueSummary[]; next_cursor: string | null }>('/dialogues')
}

export function getDialogue(id: string) {
  return request<DialogueDetail>(`/dialogues/${id}`)
}

export async function fetchDialogueMarkdown(id: string): Promise<string> {
  const response = await fetch(`${API_BASE}/dialogues/${id}/export`, {
    credentials: 'include',
  })
  if (!response.ok) {
    let message = 'Не удалось экспортировать диалог.'
    let code = `HTTP_${response.status}`
    try {
      const payload = (await response.json()) as { code?: string; message?: string }
      message = payload.message ?? message
      code = payload.code ?? code
    } catch {
      // Ответ без JSON: оставляем текст по умолчанию.
    }
    throw new ApiError(message, code)
  }
  return await response.text()
}

export function sendFeedback(messageId: string, rating: 1 | -1) {
  return request<void>(`/messages/${messageId}/feedback`, {
    method: 'POST',
    body: JSON.stringify({ rating }),
  })
}

export function createQuiz(dialogueId: string) {
  return request<{ items: QuizItem[] }>(`/dialogues/${dialogueId}/quiz`, {
    method: 'POST',
  })
}

export function getGlossary(term: string) {
  return request<GlossaryEntry>(`/glossary/${encodeURIComponent(term)}`)
}

export interface StreamHandlers {
  onMeta?: (meta: { message_id: string; provider: string; model: string }) => void
  onDelta?: (text: string) => void
  onLineRefs?: (ranges: LineRange[]) => void
  onSources?: (sources: Source[]) => void
  onDone?: (stats: { tokens_in: number; tokens_out: number; latency_ms: number }) => void
  onError?: (error: { code: string; message: string }) => void
}

function dispatchEvent(raw: string, handlers: StreamHandlers) {
  let event = 'message'
  const dataLines: string[] = []

  for (const line of raw.split('\n')) {
    if (line.startsWith('event:')) {
      event = line.slice(6).trim()
    } else if (line.startsWith('data:')) {
      dataLines.push(line.slice(5).trimStart())
    }
  }

  if (dataLines.length === 0) {
    return
  }

  let payload: Record<string, unknown>
  try {
    payload = JSON.parse(dataLines.join('\n')) as Record<string, unknown>
  } catch {
    return
  }

  switch (event) {
    case 'meta':
      handlers.onMeta?.(payload as { message_id: string; provider: string; model: string })
      break
    case 'delta':
      handlers.onDelta?.(String(payload.text ?? ''))
      break
    case 'line_refs':
      handlers.onLineRefs?.((payload.ranges as LineRange[]) ?? [])
      break
    case 'sources':
      handlers.onSources?.([payload as unknown as Source])
      break
    case 'done':
      handlers.onDone?.(payload as { tokens_in: number; tokens_out: number; latency_ms: number })
      break
    case 'error':
      handlers.onError?.(payload as { code: string; message: string })
      break
  }
}

export async function streamMessage(
  dialogueId: string,
  content: string,
  handlers: StreamHandlers,
): Promise<void> {
  const response = await fetch(`${API_BASE}/dialogues/${dialogueId}/messages`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content }),
  })

  if (!response.ok) {
    let message = 'Не удалось отправить сообщение.'
    let code = `HTTP_${response.status}`
    try {
      const payload = (await response.json()) as { code?: string; message?: string }
      message = payload.message ?? message
      code = payload.code ?? code
    } catch {
      // Ответ без JSON.
    }
    throw new ApiError(message, code)
  }

  if (!response.body) {
    throw new ApiError('Сервер не вернул поток ответа.', 'STREAM_UNAVAILABLE')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) {
      break
    }

    buffer += decoder.decode(value, { stream: true })

    let boundary = buffer.indexOf('\n\n')
    while (boundary !== -1) {
      const raw = buffer.slice(0, boundary)
      buffer = buffer.slice(boundary + 2)
      dispatchEvent(raw, handlers)
      boundary = buffer.indexOf('\n\n')
    }
  }

  buffer += decoder.decode()
  if (buffer.trim()) {
    dispatchEvent(buffer, handlers)
  }
}
