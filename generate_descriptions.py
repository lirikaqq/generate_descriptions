
import os
import time

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")

BASE_URL = "https://api.apiyi.com/v1"
MODEL = "gpt-3.5-turbo"
INPUT_FILE = "goods.xlsx"
OUTPUT_FILE = "goods_with_descriptions.xlsx"
SAVE_EVERY = 5
MAX_ATTEMPTS = 3


def generate_description(product_name, features):
    """Генерирует описание товара через API."""

    if not API_KEY:
        raise RuntimeError(
            "API_KEY не найден. Проверь файл .env"
        )

    prompt = (
        f"Напиши красивое, продающее описание для интернет-магазина "
        f"для товара '{product_name}'. Характеристики: {features}. "
        "Описание должно быть на русском, длиной 3-4 предложения, без воды."
    )

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    data = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
    }

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.post(
                f"{BASE_URL}/chat/completions",
                headers=headers,
                json=data,
                timeout=30,
            )

            if (
                response.status_code == 429
                or response.status_code >= 500
            ):
                if attempt < MAX_ATTEMPTS:
                    wait_time = 2 ** attempt
                    print(
                        f"Временная ошибка API для товара "
                        f"'{product_name}'. Попытка "
                        f"{attempt}/{MAX_ATTEMPTS}. "
                        f"Повтор через {wait_time} сек."
                    )
                    time.sleep(wait_time)
                    continue

            response.raise_for_status()

            result = response.json()
            description = (
                result["choices"][0]["message"]["content"].strip()
            )

            if not description:
                print(
                    f"API вернул пустое описание для товара "
                    f"'{product_name}'."
                )
                return None

            return description

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError,
        ):
            if attempt < MAX_ATTEMPTS:
                wait_time = 2 ** attempt
                print(
                    f"Проблема соединения для товара "
                    f"'{product_name}'. Повтор через "
                    f"{wait_time} сек."
                )
                time.sleep(wait_time)
            else:
                print(
                    f"Не удалось связаться с API для товара "
                    f"'{product_name}' после "
                    f"{MAX_ATTEMPTS} попыток."
                )
                return None

        except requests.exceptions.HTTPError:
            status = response.status_code
            print(
                f"API вернул HTTP {status} для товара "
                f"'{product_name}'."
            )

            if status in (401, 403):
                print("Проверь API-ключ и права доступа.")

            return None

        except (
            ValueError,
            KeyError,
            IndexError,
            TypeError,
        ):
            print(
                f"Не удалось разобрать ответ API для товара "
                f"'{product_name}'."
            )
            return None

    return None


def main():
    """Загружает товары, генерирует описания и сохраняет результат."""

    print("Загружаю файл...")

    try:
        df = pd.read_excel(INPUT_FILE)
    except FileNotFoundError:
        print(
            f"Ошибка: файл {INPUT_FILE} не найден. "
            "Положи его в папку со скриптом."
        )
        return
    except Exception as error:
        print(f"Не удалось прочитать Excel-файл: {error}")
        return

    required_columns = {"name", "features"}

    if not required_columns.issubset(df.columns):
        print(
            "Ошибка: в файле должны быть колонки "
            "'name' и 'features'."
        )
        return

    if "description" not in df.columns:
        df["description"] = ""

    if not API_KEY:
        print("Ошибка: API_KEY не найден. Проверь файл .env.")
        return

    print(f"Начинаю генерацию описаний для {len(df)} товаров...")

    try:
        for index, row in df.iterrows():
            existing = row["description"]

            # Пропускаем уже заполненные описания.
            if pd.notna(existing) and str(existing).strip():
                continue

            product_name = row["name"]
            features = row["features"]

            print(
                f"Обрабатываю товар {index + 1} "
                f"из {len(df)}: {product_name}..."
            )

            description = generate_description(
                product_name,
                features,
            )

            # Не записываем ошибки как готовые описания.
            if description is not None:
                df.at[index, "description"] = description

            # Сохраняем прогресс по обработанным строкам.
            if (index + 1) % SAVE_EVERY == 0:
                df.to_excel(OUTPUT_FILE, index=False)
                print(f"Промежуточный результат сохранён: {OUTPUT_FILE}")

            time.sleep(1.5)

    except KeyboardInterrupt:
        print("\nОстановка по запросу пользователя.")

    finally:
        try:
            df.to_excel(OUTPUT_FILE, index=False)
            print(f"Результаты сохранены в файл: {OUTPUT_FILE}")
        except Exception as error:
            print(f"Не удалось сохранить Excel-файл: {error}")

    print("Обработка завершена.")


if __name__ == "__main__":
    main()
