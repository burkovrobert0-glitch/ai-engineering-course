# Корпус и поиск

Из module_03 в Python 3.11 выполните в активном окружении

```powershell
python -m pip install -r requirements.txt
python -m unittest -v test_corpus
python embeddings_demo.py
python ingestion.py --embedded
python vector_store.py --embedded
python benchmark.py data/corpus
```

JSON собственного корпуса включены. Для повтора эталонного сравнения передайте benchmark.py путь к каталогу data/corpus из архива курса занятия 6. Скрипт создаёт временные индексы. Локальная база основной сборки сохраняется отдельно. Первый запуск требует загрузки весов моделей. На этом ПК кэш находится в D:/Projects/ai-engineering-course-results/module-03/hf (переменная HF_HOME). Docker для локального режима не нужен.

Повторная генерация через generate_corpus.py требует GIGACHAT_CREDENTIALS в локальном .env, расходует токены и может изменить содержание документов. После изменения корпуса пересоберите индекс.
