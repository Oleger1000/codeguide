<script setup lang="ts">
import AppIcon from './AppIcon.vue'
</script>

<template>
  <section
    class="min-h-0 min-w-0 flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm"
  >
    <header class="flex shrink-0 items-center gap-2 border-b border-slate-200 px-3 py-2.5 sm:px-4">
      <span
        class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-indigo-50 text-indigo-600"
      >
        <AppIcon name="message" :size="16" />
      </span>
      <div class="min-w-0">
        <div class="flex items-center gap-2">
          <h2 class="text-[13px] font-semibold text-slate-800">Разбор</h2>
          <span
            class="rounded-md bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium text-slate-500"
          >
            3 сообщения
          </span>
        </div>
        <p class="truncate text-[11px] text-slate-400">Python, студент, по блокам</p>
      </div>

      <button
        type="button"
        class="ml-auto inline-flex h-8 shrink-0 items-center gap-1.5 rounded-lg px-2 text-[11px] font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
      >
        <AppIcon name="download" :size="14" />
        <span class="hidden sm:inline">Экспорт</span>
      </button>
    </header>

    <div data-chat-scroll class="min-h-0 flex-1 overflow-y-auto bg-slate-50/70">
      <div class="mx-auto flex w-full max-w-3xl flex-col gap-5 px-3 py-4 sm:px-5 sm:py-5">
        <article class="flex gap-2.5 sm:gap-3">
          <div
            class="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-indigo-600 text-white"
          >
            <AppIcon name="code" :size="15" />
          </div>

          <div class="min-w-0 flex-1">
            <div class="mb-1.5 flex items-baseline gap-2">
              <span class="text-[13px] font-semibold text-slate-900">КодГид</span>
              <span class="text-[10px] text-slate-400">только что</span>
            </div>

            <p class="text-[13px] leading-6 text-slate-700">
              Разобрал
              <code class="rounded bg-slate-100 px-1 py-0.5 font-mono text-[11px] text-slate-700"
                >average_grades</code
              >. Функция считает средний балл для каждого студента и возвращает новый словарь, не
              меняя исходный.
            </p>

            <div class="mt-3 rounded-lg bg-indigo-50/70 p-3">
              <div class="flex items-center gap-1.5 text-[11px] font-semibold text-indigo-700">
                <AppIcon name="circle-check" :size="12" />
                Коротко
              </div>
              <p class="mt-1 text-[12.5px] leading-5 text-indigo-950/80">
                Если оценок нет, записываем
                <code class="rounded bg-white/70 px-1 py-0.5 font-mono text-[11px] text-indigo-800"
                  >0</code
                >. Иначе суммируем оценки, делим на количество и округляем до одного знака.
              </p>
            </div>

            <div class="mt-4">
              <h3 class="text-[11px] font-semibold text-slate-500">Как это работает</h3>
              <div
                class="mt-2 divide-y divide-slate-100 overflow-hidden rounded-lg border border-slate-200 bg-white"
              >
                <div class="flex gap-2.5 p-2.5">
                  <button
                    type="button"
                    class="mt-0.5 inline-flex h-6 shrink-0 items-center rounded-md border border-indigo-100 bg-indigo-50 px-1.5 font-mono text-[10px] font-semibold text-indigo-700 transition hover:border-indigo-200 hover:bg-indigo-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
                  >
                    5–8
                  </button>
                  <p class="text-[12.5px] leading-5 text-slate-600">
                    Перебираем пары из имени и оценок. Если список пустой, записываем
                    <code
                      class="rounded bg-slate-100 px-1 py-0.5 font-mono text-[11px] text-slate-700"
                      >0</code
                    >
                    и переходим к следующему студенту.
                  </p>
                </div>
                <div class="flex gap-2.5 p-2.5">
                  <button
                    type="button"
                    class="mt-0.5 inline-flex h-6 shrink-0 items-center rounded-md border border-indigo-100 bg-indigo-50 px-1.5 font-mono text-[10px] font-semibold text-indigo-700 transition hover:border-indigo-200 hover:bg-indigo-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
                  >
                    10–12
                  </button>
                  <p class="text-[12.5px] leading-5 text-slate-600">
                    Суммируем все оценки студента в цикле, чтобы потом найти среднее арифметическое.
                  </p>
                </div>
                <div class="flex gap-2.5 p-2.5">
                  <button
                    type="button"
                    class="mt-0.5 inline-flex h-6 shrink-0 items-center rounded-md border border-indigo-100 bg-indigo-50 px-1.5 font-mono text-[10px] font-semibold text-indigo-700 transition hover:border-indigo-200 hover:bg-indigo-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
                  >
                    14
                  </button>
                  <p class="text-[12.5px] leading-5 text-slate-600">
                    Делим сумму на количество оценок и округляем результат до одного знака после
                    запятой.
                  </p>
                </div>
              </div>
            </div>

            <div class="mt-3 flex flex-wrap items-center gap-1.5">
              <span class="mr-0.5 text-[11px] font-semibold text-slate-500">Термины</span>
              <button
                v-for="term in ['dict.items()', 'len()', 'round()']"
                :key="term"
                type="button"
                class="inline-flex h-6 items-center rounded-md border border-slate-200 bg-white px-1.5 font-mono text-[10px] font-medium text-slate-600 transition hover:border-slate-300 hover:bg-slate-50 hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
              >
                {{ term }}
              </button>
            </div>

            <button
              type="button"
              class="mt-3 flex w-full items-center gap-2 rounded-lg border border-slate-200 bg-white p-2.5 text-left transition hover:border-slate-300 hover:bg-slate-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
            >
              <span
                class="grid h-6 w-6 shrink-0 place-items-center rounded-md bg-slate-100 text-slate-500"
              >
                <AppIcon name="book" :size="13" />
              </span>
              <span class="min-w-0 flex-1">
                <span class="block text-[11px] font-semibold text-slate-500">Источник</span>
                <span class="block truncate text-[12px] text-slate-600">
                  Python 3.13,
                  <span class="font-medium text-slate-800">dict.items()</span>
                </span>
              </span>
              <AppIcon name="external" :size="13" class="shrink-0 text-slate-400" />
            </button>

            <div class="mt-2 flex items-center gap-1">
              <span class="mr-1 text-[10px] text-slate-400">Полезно?</span>
              <button
                type="button"
                aria-label="Ответ полезен"
                class="grid h-7 w-7 place-items-center rounded-md text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
              >
                <AppIcon name="thumbs-up" :size="13" />
              </button>
              <button
                type="button"
                aria-label="Ответ не полезен"
                class="grid h-7 w-7 place-items-center rounded-md text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
              >
                <AppIcon name="thumbs-down" :size="13" />
              </button>
              <button
                type="button"
                aria-label="Скопировать ответ"
                class="ml-0.5 grid h-7 w-7 place-items-center rounded-md text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
              >
                <AppIcon name="copy" :size="13" />
              </button>
            </div>
          </div>
        </article>

        <article class="flex justify-end gap-2.5 sm:gap-3">
          <div class="min-w-0 max-w-[88%]">
            <div class="mb-1.5 flex items-baseline justify-end gap-2">
              <span class="text-[10px] text-slate-400">только что</span>
              <span class="text-[13px] font-semibold text-slate-900">Вы</span>
            </div>
            <div
              class="rounded-xl rounded-tr-md bg-indigo-600 px-3.5 py-2.5 text-[13px] leading-6 text-white"
            >
              Почему здесь
              <code class="rounded bg-white/15 px-1 py-0.5 font-mono text-[11px] text-white"
                >round(..., 1)</code
              >? Что будет, если убрать второй аргумент?
            </div>
          </div>
          <div
            class="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-slate-200 text-[11px] font-semibold text-slate-600"
          >
            Вы
          </div>
        </article>

        <article class="flex gap-2.5 sm:gap-3">
          <div
            class="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-indigo-600 text-white"
          >
            <AppIcon name="code" :size="15" />
          </div>

          <div class="min-w-0 flex-1">
            <div class="mb-1.5 flex items-baseline gap-2">
              <span class="text-[13px] font-semibold text-slate-900">КодГид</span>
              <span class="text-[10px] text-slate-400">только что</span>
            </div>

            <p class="text-[13px] leading-6 text-slate-700">
              Второй аргумент
              <code class="rounded bg-slate-100 px-1 py-0.5 font-mono text-[11px] text-slate-700"
                >round</code
              >
              задаёт количество знаков после запятой. Без него Python округлит число до целого.
            </p>

            <div
              class="mt-2.5 overflow-hidden rounded-xl border border-slate-200 bg-[#0b1220] font-mono text-[11.5px] leading-5 text-slate-200"
            >
              <div class="flex">
                <span
                  class="w-8 shrink-0 select-none border-r border-white/5 py-1 text-right pr-2 text-[10px] text-slate-600"
                  >1</span
                >
                <code class="whitespace-pre px-3 py-1"
                  >round(4.6666) <span class="text-slate-500"># 5</span></code
                >
              </div>
              <div class="flex border-t border-white/5">
                <span
                  class="w-8 shrink-0 select-none border-r border-white/5 py-1 text-right pr-2 text-[10px] text-slate-600"
                  >2</span
                >
                <code class="whitespace-pre px-3 py-1"
                  >round(4.6666, 1) <span class="text-emerald-300"># 4.7</span></code
                >
              </div>
            </div>

            <p class="mt-2 text-[12px] leading-5 text-slate-500">
              Для оценок удобнее один знак:
              <span class="font-medium text-slate-700">4.7</span> вместо
              <span class="font-medium text-slate-700">5</span>.
            </p>

            <div class="mt-2 flex items-center gap-1">
              <span class="mr-1 text-[10px] text-slate-400">Полезно?</span>
              <button
                type="button"
                aria-label="Ответ полезен"
                class="grid h-7 w-7 place-items-center rounded-md text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
              >
                <AppIcon name="thumbs-up" :size="13" />
              </button>
              <button
                type="button"
                aria-label="Ответ не полезен"
                class="grid h-7 w-7 place-items-center rounded-md text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
              >
                <AppIcon name="thumbs-down" :size="13" />
              </button>
              <button
                type="button"
                aria-label="Скопировать ответ"
                class="ml-0.5 grid h-7 w-7 place-items-center rounded-md text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
              >
                <AppIcon name="copy" :size="13" />
              </button>
            </div>
          </div>
        </article>

        <p class="pb-1 text-center text-[10px] text-slate-400">
          КодГид может ошибаться. Проверяйте важные выводы.
        </p>
      </div>
    </div>

    <footer class="shrink-0 border-t border-slate-200 bg-white p-3 sm:p-4">
      <div
        class="rounded-xl border border-slate-200 bg-white p-2 shadow-sm transition focus-within:border-indigo-300 focus-within:ring-2 focus-within:ring-indigo-100"
      >
        <textarea
          rows="2"
          class="block w-full resize-none border-0 bg-transparent px-2 pt-1 text-[13px] leading-5 text-slate-800 outline-none placeholder:text-slate-400"
          placeholder="Спросите о коде: «почему здесь цикл?», «объясни проще»…"
        />
        <div class="mt-1 flex items-center gap-1.5 border-t border-slate-100 px-1 pt-2">
          <button
            type="button"
            class="inline-flex h-7 shrink-0 items-center gap-1 whitespace-nowrap rounded-lg border border-slate-200 bg-slate-50 px-2 text-[11px] font-medium text-slate-600 transition hover:border-slate-300 hover:bg-white hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
          >
            <AppIcon name="arrow-down" :size="12" />
            Проще
          </button>
          <button
            type="button"
            class="inline-flex h-7 shrink-0 items-center gap-1 whitespace-nowrap rounded-lg border border-slate-200 bg-slate-50 px-2 text-[11px] font-medium text-slate-600 transition hover:border-slate-300 hover:bg-white hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1"
          >
            <AppIcon name="question" :size="12" />
            Проверить меня
          </button>
          <div class="ml-auto flex shrink-0 items-center gap-2">
            <span class="hidden text-[10px] tabular-nums text-slate-400 sm:inline">0 / 4000</span>
            <button
              type="button"
              aria-label="Отправить сообщение"
              class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-indigo-600 text-white shadow-sm transition hover:bg-indigo-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2"
            >
              <AppIcon name="send" :size="15" />
            </button>
          </div>
        </div>
      </div>
      <p class="mt-1.5 hidden text-center text-[10px] text-slate-400 sm:block">
        Enter: отправить. Shift + Enter: новая строка
      </p>
    </footer>
  </section>
</template>
