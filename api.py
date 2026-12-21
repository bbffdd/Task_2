import allure
import requests

from data import BASE_URL


def _auth_headers(token):
    if token:
        return {'Authorization': token}
    return {}


@allure.step('Регистрация пользователя')
def register_user(payload):
    return requests.post(f'{BASE_URL}/auth/register', json=payload, timeout=60)


@allure.step('Авторизация пользователя')
def login_user(payload):
    return requests.post(f'{BASE_URL}/auth/login', json=payload, timeout=60)


@allure.step('Изменение данных пользователя')
def update_user(payload, token=None):
    return requests.patch(
        f'{BASE_URL}/auth/user',
        json=payload,
        headers=_auth_headers(token),
        timeout=60,
    )


@allure.step('Получение ингредиентов')
def get_ingredients():
    return requests.get(f'{BASE_URL}/ingredients', timeout=60)


@allure.step('Создание заказа')
def create_order(payload, token=None):
    return requests.post(
        f'{BASE_URL}/orders',
        json=payload,
        headers=_auth_headers(token),
        timeout=60,
    )


@allure.step('Получение заказов пользователя')
def get_user_orders(token=None):
    return requests.get(
        f'{BASE_URL}/orders',
        headers=_auth_headers(token),
        timeout=60,
    )


@allure.step('Удаление пользователя')
def delete_user(token):
    return requests.delete(
        f'{BASE_URL}/auth/user',
        headers=_auth_headers(token),
        timeout=60,
    )
