# RAG по производственным документам

Для повторяемой проверки в data/corpus включены 28 документов из комплекта занятия 7. Разметка вопросов соответствует этой версии. В data/corpus_conflict хранится отдельная отменённая редакция для эксперимента. Для работы нужен Python 3.11. Из module_04 в активном окружении выполните

```powershell
python -m pip install -r requirements.txt
python -m unittest -v test_rag
python ingestion.py --embedded
```

Первая сборка загружает веса paraphrase-multilingual-MiniLM-L12-v2. При работе на этом ПК их локальный кэш лежит в D:/Projects/ai-engineering-course-results/module-03/hf (переменная HF_HOME). Docker в режиме embedded не требуется.

Для ответов и оценивания задайте GIGACHAT_CREDENTIALS в локальном .env в корне проекта. Запускайте команды по одной, поскольку локальный Qdrant держит блокировку каталога.

```powershell
python rag_assistant.py --embedded
python rag_assistant.py --embedded --case
python evaluate_rag.py --embedded
python evaluate_rag.py --embedded --sweep
python evaluate_rag.py --embedded --conflict
```

В интерактивном режиме можно ввести q12 для вопроса из базы или q13 для проверки отказа. Обычная оценка включает все 13 вопросов. Таблица --sweep учитывает только 9 вопросов с эталонными фактами, проверяя шесть вариантов нарезки. Оценивание использует токены GigaChat. После штатного окончания восстанавливается индекс 600/150. При аварийном прерывании проверьте, что в data/corpus не осталось экспериментальной копии REGL-GEN-01-OLD.json, и повторите сборку.

Сохранённые результаты находятся в runs. Ответы модели и вердикты при повторных вызовах могут измениться.
