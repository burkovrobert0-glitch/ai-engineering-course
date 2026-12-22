# Модуль 2. Обращения сотрудников

Команды PowerShell из корня проекта для Python 3.11

```powershell
py -3.11 -m venv module_02\.venv
.\module_02\.venv\Scripts\python.exe -m pip install -r module_02\requirements.txt
.\module_02\.venv\Scripts\python.exe -m unittest discover -s module_02 -v
```

Для двух следующих запусков нужен ключ GIGACHAT_CREDENTIALS в локальном файле .env в корне проекта. Запросы расходуют токены. Проверка TLS использует доверенные сертификаты системы.

```powershell
.\module_02\.venv\Scripts\python.exe module_02\prompt_lab.py
.\module_02\.venv\Scripts\python.exe module_02\structured_output.py
```

В первом скрипте модель GigaChat-2 получает текст обращения без эталонной категории. Второй скрипт отбирает заявки по схеме Pydantic и реестру оборудования. Два обращения из шести отправляются на ручную проверку до вызова модели. Запись в базу имитируется подсчётом принятых карточек.

[Вывод классификатора](runs/strategies.txt) · [Проверка карточек](runs/cards.txt) · [Выводы по практикам](../REFLECTION.md)

Счётчик в конце файлов общий для нескольких модулей. Для оценки отдельного запуска используй строку «В этом запуске». Остаток по учебному лимиту не отражает баланс в личном кабинете.
