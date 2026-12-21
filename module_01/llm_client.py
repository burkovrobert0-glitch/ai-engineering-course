"""Занятия 2 и 3. Параметры запроса и резервная модель GigaChat."""

import argparse
import os
import time
import ssl
from pathlib import Path

from dotenv import load_dotenv
from gigachat import GigaChat

import token_tracker

# Ключи берутся из .env в корне проекта (создан в Занятии 1)
load_dotenv(Path(__file__).parent.parent / ".env")


# ====================================================================
#  НАСТРОЙКИ СТУДЕНТА — меняй только этот блок
# ====================================================================

# TODO 1: впиши свой вопрос на русском языке.
# Возьми рабочий вопрос, а не "привет". Например:
#   "Перечисли 3 причины остановки конвейера и что проверить в каждом случае."
MY_QUESTION = "На линии фасовки счётчик показывает больше упаковок, чем выпущено. Назови три возможные причины расхождения и для каждой укажи, какие данные из журнала событий помогут её проверить."

# TODO 2: температура — насколько свободно отвечает модель.
#   0.0 = строго и предсказуемо (один и тот же ответ на один и тот же вопрос)
#   1.0 = разнообразно и "творчески" (ответы будут отличаться)
# В практике Занятия 2 ты запустишь файл дважды с 0.0 и дважды с 1.0 и сравнишь.
TEMPERATURE = 0.0

# TODO 3: max_tokens — потолок длины ответа.
#   Если ответ обрывается на полуслове, в выводе будет finish_reason = length.
#   Попробуй 50 (ответ обрежется) и 500 (ответ поместится целиком).
MAX_TOKENS = 500

# TODO 4: system prompt — "роль" модели. Задаёт тон и рамки ответа.
#   Попробуй минимум два варианта, например:
#     "Ты - строгий технический специалист, отвечаешь кратко и по делу."
#     "Ты - терпеливый наставник, объясняешь как новичку, с примерами."
SYSTEM_PROMPT = "Ты - терпеливый наставник, объясняешь как новичку, с примерами."


# ====================================================================
#  КОД НИЖЕ УЖЕ РАБОТАЕТ — менять не нужно, но прочитай его
# ====================================================================

def call_gigachat(question: str, *, model: str, credentials: str) -> dict:
    """Спрашивает GigaChat. Возвращает ответ, токены и причину остановки."""
    if not credentials:
        raise ValueError("Нет ключа для модели")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    with GigaChat(
        credentials=credentials,
        scope=os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS"),
        ssl_context=ssl.create_default_context(),
        timeout=30,
        base_url="https://api.giga.chat/v1",
    ) as client:
        response = client.chat({
            "messages": messages,
            "model": model,
            "temperature": TEMPERATURE,
            "max_tokens": MAX_TOKENS,
        })

    usage = response.usage
    token_tracker.record(model, usage.prompt_tokens, usage.completion_tokens)

    return {
        "answer": response.choices[0].message.content,
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "total_tokens": usage.total_tokens,
        "finish_reason": response.choices[0].finish_reason,
    }


def ask_llm(question: str, *, demo_failure: bool = False) -> tuple:
    """Одна попытка на основной модели и одна на резервной при ошибке."""
    primary = os.getenv("GIGACHAT_CREDENTIALS", "")
    backup = os.getenv("GIGACHAT_BACKUP_CREDENTIALS") or primary
    if demo_failure:
        # Меняем только локальное значение, оставляя .env и резерв без изменений.
        primary = "сломанный_ключ"

    start = time.perf_counter()
    try:
        result = call_gigachat(question, model="GigaChat-2", credentials=primary)
        provider = "GigaChat"
    except Exception as error:
        # Не печатаем тело ответа или заголовки с ключом.
        print(f"Основной запрос не выполнен ({type(error).__name__}). Пробую GigaChat-2-Pro.")
        result = call_gigachat(question, model="GigaChat-2-Pro", credentials=backup)
        provider = "GigaChat-2-Pro"
    return result, provider, time.perf_counter() - start


def main(demo_failure: bool = False) -> int:
    if not MY_QUESTION:
        print("Сначала впиши свой вопрос в MY_QUESTION (TODO 1) и сохрани файл.")
        return 1

    print("=" * 60)
    print("ВЫЗОВ LLM")
    print("=" * 60)
    print(f"Вопрос      : {MY_QUESTION}")
    print(f"temperature : {TEMPERATURE}")
    print(f"max_tokens  : {MAX_TOKENS}")
    print(f"роль        : {SYSTEM_PROMPT}")
    print()

    try:
        result, provider, latency = ask_llm(MY_QUESTION, demo_failure=demo_failure)
    except Exception as e:
        print(f"Обе попытки не удались ({type(e).__name__}). Проверьте ключи и доступ к API.")
        return 1

    print(f"[{provider}] ответил за {latency:.2f} сек.")
    print()
    print(f"Ответ: {result['answer']}")
    print()
    print(f"Токены: {result['total_tokens']} "
          f"(вход: {result['prompt_tokens']}, выход: {result['completion_tokens']})")
    print(f"finish_reason: {result['finish_reason']}")

    if result["finish_reason"] == "length":
        print("  ^ ответ обрезан по лимиту max_tokens — увеличь MAX_TOKENS")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo-failure", action="store_true",
                        help="Подставить неверный ключ только для основного запроса")
    raise SystemExit(main(parser.parse_args().demo_failure))
