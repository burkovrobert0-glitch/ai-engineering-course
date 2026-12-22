# Модуль 5 — Оркестрация LLM-сценариев (занятия 9–10)

Цепочки LCEL на LangChain: сценарий ПромТеха «классификация → выбор ветки →
ответ или поиск по базе», диалог с памятью поверх RAG и маршрутизация
обращений с передачей человеку.

## Файлы

| Файл | Занятие | Что делает |
|---|---|---|
| `simple_chain.py` | 9 | Полная цепочка сценария: классификация → RAG или генерация → карточка результата |
| `rag_lcel.py` | 10 | Диалог с памятью: переформулировка уточняющих вопросов, скользящее окно истории |
| `multi_chain.py` | 10 | Маршрутизация technical / general / safety на правилах + вилка RunnableBranch |
| `rag_stub.py` | — | Заглушка RAG-звена Модуля 4 (менять не нужно). Контракт: `answer(question) -> {"answer", "sources"}` |
| `rag_adapter.py` | — | Мост к готовому Модулю 4: тот же контракт `answer(question)` поверх `rag_assistant` (менять не нужно) |
| `data/requests.json` | 9 | Демо-обращения для цепочки |
| `data/routing_cases.json` | 10 | 20 контрольных случаев маршрутизации |
| `data/equipment_registry.json` | 10 | Реестр оборудования (копия из Модуля 2) |
| `final_script/` | — | Эталонные решения (не подглядывать до сдачи) |

## Запуск

В каталоге module_05 используйте Python 3.11 в виртуальном окружении. Для запросов к GigaChat укажите GIGACHAT_CREDENTIALS в переменных окружения или в локальном .env в корне репозитория.

```powershell
python -m pip install -r requirements.txt
python -m unittest
python rag_stub.py
python simple_chain.py
python rag_lcel.py --stats
python rag_lcel.py
python multi_chain.py --dry
python multi_chain.py
```

Тесты, rag_stub.py, --stats и --dry работают без ключа. Поиск в основных сценариях учебный, через rag_stub. Дополнительный rag_adapter требует соседнего module_04 с зависимостями и индексом Qdrant. Результаты запусков лежат в runs.
