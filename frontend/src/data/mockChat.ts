import type { ChatMessage } from '@/types/chat'

export const demoMessages: ChatMessage[] = [
  {
    id: 'demo-assistant-1',
    role: 'assistant',
    content:
      'Разобрал average_grades. Функция считает средний балл для каждого студента и возвращает новый словарь, не меняя исходный.',
    summary:
      'Если оценок нет, записываем 0. Иначе суммируем оценки, делим на количество и округляем до одного знака.',
    steps: [
      {
        range: '5–8',
        text: 'Перебираем пары из имени и оценок. Если список пустой, записываем 0 и переходим к следующему студенту.',
      },
      {
        range: '10–12',
        text: 'Суммируем все оценки студента в цикле, чтобы потом найти среднее арифметическое.',
      },
      {
        range: '14',
        text: 'Делим сумму на количество оценок и округляем результат до одного знака после запятой.',
      },
    ],
    terms: ['dict.items()', 'len()', 'round()'],
    sources: [
      {
        title: 'Python 3.13, dict.items()',
        url: 'https://docs.python.org/3/library/stdtypes.html#dict.items',
        chunk_id: 'python-dict-items',
      },
    ],
    rating: null,
  },
  {
    id: 'demo-user-1',
    role: 'user',
    content: 'Почему здесь round(..., 1)? Что будет, если убрать второй аргумент?',
  },
  {
    id: 'demo-assistant-2',
    role: 'assistant',
    content:
      'Второй аргумент round задаёт количество знаков после запятой. Без него Python округлит число до целого.\n\nДля оценок удобнее один знак: 4.7 вместо 5.',
    lineRefs: [{ start: 14, end: 14 }],
    rating: null,
  },
]
