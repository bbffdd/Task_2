import pytest

from api import delete_user, get_ingredients, login_user, register_user
from helpers import generate_user_data


@pytest.fixture
def new_user_data():
    # данные для тестов регистрации и очистки созданного пользователя
    user_data = generate_user_data()
    yield user_data
    # если пользователь был создан, удаляем его после теста
    response = login_user(user_data)
    assert response.status_code == 200
    response = delete_user(response.json()['accessToken'])
    assert response.status_code == 202


@pytest.fixture
def user_data():
    # данные для запросов, которые не создают пользователя
    return generate_user_data()


@pytest.fixture
def ingredient_ids():
    # живые идентификаторы нужны только для одного реального заказа
    response = get_ingredients()
    assert response.status_code == 200
    body = response.json()
    assert body['success'] is True
    return [ingredient['_id'] for ingredient in body['data']]


@pytest.fixture
def user():
    # создаём пользователя и даём токен тестам с авторизацией
    user_data = generate_user_data()
    response = register_user(user_data)
    token = response.json().get('accessToken')
    try:
        assert response.status_code == 200
        yield user_data, token
    finally:
        # удаляем пользователя независимо от результата теста
        if token:
            response = delete_user(token)
            assert response.status_code == 202
