"""Первый вызов GigaChat и сравнение двух моделей одного провайдера."""

import argparse
import os
import ssl
import time
from pathlib import Path

from dotenv import load_dotenv
from gigachat import GigaChat

QUESTION = "Что такое RAG в контексте языковых моделей? Ответь в 2-3 предложениях."
MODELS = ("GigaChat-2", "GigaChat-2-Pro")


def call_gigachat(question: str, model: str, credentials: str) -> dict:
    with GigaChat(
        credentials=credentials,
        model=model,
        ssl_context=ssl.create_default_context(),
        timeout=45,
    ) as client:
        start = time.perf_counter()
        response = client.chat(question)
        latency = time.perf_counter() - start

    return {
        "answer": response.choices[0].message.content,
        "tokens": response.usage.total_tokens,
        "latency": latency,
    }


def main(compare: bool = False) -> int:
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    credentials = os.getenv("GIGACHAT_CREDENTIALS", "").strip()
    if not credentials:
        print("Заполните GIGACHAT_CREDENTIALS в .env в корне проекта.")
        return 1

    models = MODELS if compare else (os.getenv("GIGACHAT_MODEL") or MODELS[0],)
    print(f"Вопрос: {QUESTION}")
    failed = False
    for model in models:
        print(f"\n=== {model} ===")
        try:
            result = call_gigachat(QUESTION, model, credentials)
        except Exception as error:
            # Ответ сервера может содержать конфиденциальные данные.
            print(f"Ошибка запроса: {type(error).__name__}")
            failed = True
            continue
        print(f"Ответ: {result['answer']}")
        print(f"Токены: {result['tokens']} | Время запроса: {result['latency']:.2f} с")
    return int(failed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true", help="Сравнить две модели GigaChat")
    raise SystemExit(main(parser.parse_args().compare))
