import allure
import requests

from data import BASE_URL

class Api:
    BASE_URL = BASE_URL
    @staticmethod
    def _auth_headers(token):
        if token:
            return {'Authorization': token}
        return {}

    @classmethod
    @allure.step('Регистрация пользователя')
    def register_user(cls, payload):
            return requests.post(f'{cls.BASE_URL}/auth/register', json=payload, timeout=60)

    @classmethod
    @allure.step('Авторизация пользователя')
    def login_user(cls, payload):
        return requests.post(f'{cls.BASE_URL}/auth/login', json=payload, timeout=60)

    @classmethod
    @allure.step('Изменение данных пользователя')
    def update_user(cls, payload, token=None):
        return requests.patch(
            f'{cls.BASE_URL}/auth/user',
            json=payload,
            headers=cls._auth_headers(token),
            timeout=60,
        )
    
    @classmethod
    @allure.step('Получение ингредиентов')
    def get_ingredients(cls):
        return requests.get(f'{cls.BASE_URL}/ingredients', timeout=60)

    @classmethod
    @allure.step('Создание заказа')
    def create_order(cls, payload, token=None):
        return requests.post(
            f'{cls.BASE_URL}/orders',
            json=payload,
            headers=cls._auth_headers(token),
            timeout=60,
        )

    @classmethod
    @allure.step('Получение заказов пользователя')
    def get_user_orders(cls, token=None):
        return requests.get(
            f'{cls.BASE_URL}/orders',
            headers=cls._auth_headers(token),
            timeout=60,
        )

    @classmethod
    @allure.step('Удаление пользователя')
    def delete_user(cls, token):
        return requests.delete(
            f'{cls.BASE_URL}/auth/user',
            headers=cls._auth_headers(token),
            timeout=60,
        )
