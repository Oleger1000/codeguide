export type CodeTone =
  | 'plain'
  | 'keyword'
  | 'function'
  | 'string'
  | 'number'
  | 'comment'
  | 'operator'
  | 'builtin'
  | 'property'

export interface CodeToken {
  text: string
  tone?: CodeTone
}

export interface CodeLine {
  number: number
  tokens: CodeToken[]
  ref?: boolean
  active?: boolean
}

export const sampleFileName = 'grades.py'
export const sampleLanguage = 'Python'
export const sampleStats = '25 строк, 0,6 КБ'

export const codeLines: CodeLine[] = [
  {
    number: 1,
    tokens: [
      { text: 'def ', tone: 'keyword' },
      { text: 'average_grades', tone: 'function' },
      { text: '(students):' },
    ],
  },
  {
    number: 2,
    tokens: [{ text: '    """Считает средний балл каждого студента."""', tone: 'string' }],
  },
  {
    number: 3,
    tokens: [
      { text: '    result', tone: 'plain' },
      { text: ' = ', tone: 'operator' },
      { text: '{}', tone: 'plain' },
    ],
  },
  { number: 4, tokens: [] },
  {
    number: 5,
    ref: true,
    tokens: [
      { text: '    ', tone: 'plain' },
      { text: 'for ', tone: 'keyword' },
      { text: 'name, grades ', tone: 'plain' },
      { text: 'in ', tone: 'keyword' },
      { text: 'students', tone: 'plain' },
      { text: '.items()', tone: 'property' },
      { text: ':', tone: 'plain' },
    ],
  },
  {
    number: 6,
    ref: true,
    active: true,
    tokens: [
      { text: '        ', tone: 'plain' },
      { text: 'if ', tone: 'keyword' },
      { text: 'not ', tone: 'keyword' },
      { text: 'grades', tone: 'plain' },
      { text: ':', tone: 'plain' },
    ],
  },
  {
    number: 7,
    ref: true,
    tokens: [
      { text: '            result', tone: 'plain' },
      { text: '[', tone: 'plain' },
      { text: 'name', tone: 'plain' },
      { text: ']', tone: 'plain' },
      { text: ' = ', tone: 'operator' },
      { text: '0', tone: 'number' },
    ],
  },
  {
    number: 8,
    ref: true,
    tokens: [
      { text: '            ', tone: 'plain' },
      { text: 'continue', tone: 'keyword' },
    ],
  },
  { number: 9, tokens: [] },
  {
    number: 10,
    ref: true,
    tokens: [
      { text: '        total', tone: 'plain' },
      { text: ' = ', tone: 'operator' },
      { text: '0', tone: 'number' },
    ],
  },
  {
    number: 11,
    ref: true,
    tokens: [
      { text: '        ', tone: 'plain' },
      { text: 'for ', tone: 'keyword' },
      { text: 'grade ', tone: 'plain' },
      { text: 'in ', tone: 'keyword' },
      { text: 'grades', tone: 'plain' },
      { text: ':', tone: 'plain' },
    ],
  },
  {
    number: 12,
    ref: true,
    tokens: [
      { text: '            total', tone: 'plain' },
      { text: ' += ', tone: 'operator' },
      { text: 'grade', tone: 'plain' },
    ],
  },
  { number: 13, tokens: [] },
  {
    number: 14,
    ref: true,
    tokens: [
      { text: '        result', tone: 'plain' },
      { text: '[', tone: 'plain' },
      { text: 'name', tone: 'plain' },
      { text: ']', tone: 'plain' },
      { text: ' = ', tone: 'operator' },
      { text: 'round', tone: 'builtin' },
      { text: '(', tone: 'plain' },
      { text: 'total', tone: 'plain' },
      { text: ' / ', tone: 'operator' },
      { text: 'len', tone: 'builtin' },
      { text: '(', tone: 'plain' },
      { text: 'grades', tone: 'plain' },
      { text: '), ', tone: 'plain' },
      { text: '1', tone: 'number' },
      { text: ')', tone: 'plain' },
    ],
  },
  { number: 15, tokens: [] },
  {
    number: 16,
    tokens: [
      { text: '    ', tone: 'plain' },
      { text: 'return ', tone: 'keyword' },
      { text: 'result', tone: 'plain' },
    ],
  },
  { number: 17, tokens: [] },
  { number: 18, tokens: [] },
  {
    number: 19,
    tokens: [
      { text: 'students', tone: 'plain' },
      { text: ' = ', tone: 'operator' },
      { text: '{', tone: 'plain' },
    ],
  },
  {
    number: 20,
    tokens: [
      { text: '    "Анна"', tone: 'string' },
      { text: ': [', tone: 'plain' },
      { text: '5', tone: 'number' },
      { text: ', ', tone: 'plain' },
      { text: '4', tone: 'number' },
      { text: ', ', tone: 'plain' },
      { text: '5', tone: 'number' },
      { text: ', ', tone: 'plain' },
      { text: '5', tone: 'number' },
      { text: '],', tone: 'plain' },
    ],
  },
  {
    number: 21,
    tokens: [
      { text: '    "Илья"', tone: 'string' },
      { text: ': [', tone: 'plain' },
      { text: '3', tone: 'number' },
      { text: ', ', tone: 'plain' },
      { text: '4', tone: 'number' },
      { text: ', ', tone: 'plain' },
      { text: '4', tone: 'number' },
      { text: '],', tone: 'plain' },
    ],
  },
  {
    number: 22,
    tokens: [
      { text: '    "Мария"', tone: 'string' },
      { text: ': [],', tone: 'plain' },
    ],
  },
  {
    number: 23,
    tokens: [{ text: '}', tone: 'plain' }],
  },
  { number: 24, tokens: [] },
  {
    number: 25,
    tokens: [
      { text: 'print', tone: 'builtin' },
      { text: '(', tone: 'plain' },
      { text: 'average_grades', tone: 'builtin' },
      { text: '(', tone: 'plain' },
      { text: 'students', tone: 'plain' },
      { text: '))', tone: 'plain' },
    ],
  },
]

export const sampleCode = codeLines
  .map((line) => line.tokens.map((token) => token.text).join(''))
  .join('\n')
