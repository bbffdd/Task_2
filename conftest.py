import pytest

from api import Api
from helpers import generate_user_data


@pytest.fixture
def new_user_data():
    # данные для тестов регистрации и очистки созданного пользователя
    user_data = generate_user_data()
    yield user_data
    # если пользователь был создан, удаляем его после теста
    response = Api.login_user(user_data)
    response = Api.delete_user(response.json()['accessToken'])



@pytest.fixture
def ingredient_ids():
    # живые идентификаторы нужны только для одного реального заказа
    response = Api.get_ingredients()
    body = response.json()
    return [ingredient['_id'] for ingredient in body['data']]


@pytest.fixture
def user():
    # создаём пользователя и даём токен тестам с авторизацией
    user_data = generate_user_data()
    response = Api.register_user(user_data)
    token = response.json().get('accessToken')
    try:
        yield user_data, token
    finally:
        # удаляем пользователя независимо от результата теста
        if token:
            Api.delete_user(token)