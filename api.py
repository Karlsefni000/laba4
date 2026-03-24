"""
api.py — Библиотека методов REST API сервиса PetFriends
Документация: https://petfriends.skillfactory.ru/apidocs/
"""

import requests
from requests_toolbelt.multipart.encoder import MultipartEncoder


def _safe_json(response: requests.Response):
    """Безопасный парсинг ответа: при ошибке (HTML вместо JSON) возвращает dict."""
    try:
        return response.json()
    except Exception:
        return {"message": response.text, "status_code": response.status_code}


class PetFriends:
    """Класс-клиент для работы с REST API сервиса PetFriends."""

    BASE_URL = "https://petfriends.skillfactory.ru"

    # ──────────────────────────────────────────
    # 1. Получение ключа авторизации
    # ──────────────────────────────────────────

    def get_api_key(self, email: str, password: str) -> tuple[int, dict]:
        """
        Получить уникальный API-ключ пользователя.

        :param email:    Email зарегистрированного пользователя.
        :param password: Пароль пользователя.
        :return:         (status_code, body_dict).  body['key'] при успехе.
        """
        response = requests.get(
            url=f"{self.BASE_URL}/api/key",
            headers={"email": email, "password": password},
        )
        return response.status_code, _safe_json(response)

    # ──────────────────────────────────────────
    # 2. Получение списка питомцев
    # ──────────────────────────────────────────

    def get_list_of_pets(self, auth_key: dict, filter: str = "") -> tuple[int, dict]:
        """
        Получить список питомцев.

        :param auth_key: Словарь {'key': '...'}.
        :param filter:   '' — все питомцы, 'my_pets' — только свои.
        :return: (status_code, body_dict).  body['pets'] — список при успехе.
        """
        response = requests.get(
            url=f"{self.BASE_URL}/api/pets",
            headers={"auth_key": auth_key["key"]},
            params={"filter": filter} if filter else {},
        )
        return response.status_code, _safe_json(response)

    # ──────────────────────────────────────────
    # 3. Добавление питомца с фотографией
    # ──────────────────────────────────────────

    def add_new_pet(
        self,
        auth_key: dict,
        name: str,
        animal_type: str,
        age: str,
        pet_photo: str,
    ) -> tuple[int, dict]:
        """Создать карточку питомца с фотографией (путь к файлу)."""
        data = MultipartEncoder(
            fields={
                "name": name,
                "animal_type": animal_type,
                "age": age,
                "pet_photo": (pet_photo, open(pet_photo, "rb"), "image/jpeg"),
            }
        )
        response = requests.post(
            url=f"{self.BASE_URL}/api/pets",
            headers={"auth_key": auth_key["key"], "Content-Type": data.content_type},
            data=data,
        )
        return response.status_code, _safe_json(response)

    # ──────────────────────────────────────────
    # 4. Добавление питомца без фотографии
    # ──────────────────────────────────────────

    def create_pet_simple(
        self,
        auth_key: dict,
        name: str,
        animal_type: str,
        age: str,
    ) -> tuple[int, dict]:
        """Создать карточку питомца без фотографии."""
        data = MultipartEncoder(
            fields={"name": name, "animal_type": animal_type, "age": age}
        )
        response = requests.post(
            url=f"{self.BASE_URL}/api/create_pet_simple",
            headers={"auth_key": auth_key["key"], "Content-Type": data.content_type},
            data=data,
        )
        return response.status_code, _safe_json(response)

    # ──────────────────────────────────────────
    # 5. Обновление данных питомца
    # ──────────────────────────────────────────

    def update_pet_info(
        self,
        auth_key: dict,
        pet_id: str,
        name: str,
        animal_type: str,
        age: str,
    ) -> tuple[int, dict]:
        """Изменить имя, вид и возраст существующего питомца."""
        data = MultipartEncoder(
            fields={"name": name, "animal_type": animal_type, "age": age}
        )
        response = requests.put(
            url=f"{self.BASE_URL}/api/pets/{pet_id}",
            headers={"auth_key": auth_key["key"], "Content-Type": data.content_type},
            data=data,
        )
        return response.status_code, _safe_json(response)

    # ──────────────────────────────────────────
    # 6. Удаление питомца
    # ──────────────────────────────────────────

    def delete_pet(self, auth_key: dict, pet_id: str) -> tuple[int, str]:
        """Удалить карточку питомца по ID. Возвращает (status_code, text)."""
        response = requests.delete(
            url=f"{self.BASE_URL}/api/pets/{pet_id}",
            headers={"auth_key": auth_key["key"]},
        )
        return response.status_code, response.text

    # ──────────────────────────────────────────
    # 7. Загрузка / замена фотографии питомца
    # ──────────────────────────────────────────

    def add_pet_photo(
        self,
        auth_key: dict,
        pet_id: str,
        pet_photo: str,
    ) -> tuple[int, dict]:
        """Загрузить или заменить фотографию питомца (путь к JPEG/PNG файлу)."""
        data = MultipartEncoder(
            fields={
                "pet_photo": (pet_photo, open(pet_photo, "rb"), "image/jpeg"),
            }
        )
        response = requests.post(
            url=f"{self.BASE_URL}/api/pets/set_photo/{pet_id}",
            headers={"auth_key": auth_key["key"], "Content-Type": data.content_type},
            data=data,
        )
        return response.status_code, _safe_json(response)
