"""Load a movie from OMDb and format the fields shown in the notebook."""

import requests


URL = "https://www.omdbapi.com/"
FIELDS = {
    "Название": "Title",
    "Год": "Year",
    "Жанр": "Genre",
    "Режиссёр": "Director",
    "Актёры": "Actors",
    "Рейтинг IMDb": "imdbRating",
}


def fetch_movie(title, api_key):
    if not title.strip() or not api_key.strip():
        raise ValueError("Укажите название фильма и ключ OMDb.")
    try:
        response = requests.get(URL, params={"t": title.strip(), "apikey": api_key}, timeout=15)
    except requests.RequestException:
        raise RuntimeError("Запрос к OMDb не удался. Проверьте соединение и повторите попытку.") from None
    if response.status_code in (401, 403):
        raise RuntimeError("OMDb отклонил API-ключ.")
    if response.status_code != 200:
        raise RuntimeError(f"Ошибка OMDb (HTTP {response.status_code}).")
    try:
        data = response.json()
    except ValueError:
        raise RuntimeError("OMDb вернул некорректный JSON.") from None
    if not isinstance(data, dict):
        raise RuntimeError("Неожиданный формат ответа OMDb.")
    if data.get("Response") != "True":
        error = str(data.get("Error", "")).casefold()
        if "not found" in error:
            raise LookupError("Фильм не найден.")
        if "api key" in error:
            raise RuntimeError("OMDb отклонил API-ключ.")
        raise RuntimeError("OMDb не вернул данные о фильме.")
    return data


def movie_fields(movie):
    return {label: movie.get(field) or "Нет данных" for label, field in FIELDS.items()}
