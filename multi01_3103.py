import requests
from concurrent.futures import ProcessPoolExecutor, as_completed
import os

def download_and_safe(url, timeout=10):
    """
    Загружает страницу по URL и сохраняет в файл в папке downloads.
    Возвращает строку с результатом.
       Args:
        url (str): ссылка на сайт для сохранения данных
        timeout (int, optional): время ожидания сайта. По умолчанию, 10 с.

    Raises:
        requests.exceptions.RequestException: исключение о том, что сайт не доступен

    Returns:
        str: сообщение о результатах работы
    """
    filename = url.replace("https://", "").replace("http://", "")
    filename = filename.replace("/", "_").replace(":", "_").replace("?", "_").replace("&", "_") + ".html"

    print(f"Начало загрузки: {url} -> {filename}")

    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()

        # Создаём папку, если её нет
        os.makedirs("downloads", exist_ok=True)

        # Сохраняем текст страницы в файл
        filepath = os.path.join("downloads", filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(response.text)
        
        if(response.status_code != 200):
            raise requests.exceptions.RequestException
        return f"Успешно: {url} -> {filepath} (размер {len(response.text)} символов)"

    except requests.exceptions.RequestException as e:
        return f"Ошибка запроса {url}: {e}"
    except Exception as e:
        return f"Другая ошибка при обработке {url}: {e}"
    

def check_url_status(url, timeout=5):
    print(f"Начало работы с {url}")
    try:
        response = requests.get(url, timeout=timeout)
        if(response.status_code != 200):
            raise requests.exceptions.RequestException
        return f"{url=}: {response.status_code}"
    except requests.exceptions.RequestException as e:
        return f"{url=}: Ошибка - {e}"

def main():
    urls = [
        ("https://habr.com/ru/specials/989170/", 5),
        ("https://ru.ruwiki.ru/wiki/Параллельные_вычисления", 5),
        ("https://yandex.ru/video/preview/1750054940682850345", 5),
        ("https://habr.com/ru/articles/1016256/", 5),
        ("https://www.youtube.com/", 5)
    ]
    
    with ProcessPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(download_and_safe, url, timeout): (url, timeout) 
                   for url, timeout in urls} # обработка объектов типа Future
        for future in as_completed(futures):
            try:
                result = future.result()
            except Exception as e:
                result = f"Необработанная ошибка: {e}"
            print(result)

if __name__ == '__main__':
    main()