import allure
import pytest

from api import login_user, register_user, update_user
from data import (
    MSG_REQUIRED_FIELDS,
    MSG_UNAUTHORIZED,
    MSG_USER_EXISTS,
    MSG_WRONG_CREDENTIALS,
    UPDATED_NAME,
)
from helpers import generate_email


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Регистрация пользователя')
class TestRegister:

    @allure.title('Регистрация уникального пользователя возвращает 200 и данные пользователя')
    def test_register_unique_user(self, new_user_data):
        # отправляем данные нового пользователя
        response = register_user(new_user_data)
        # проверяем статус и тело успешного ответа
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['email'] == new_user_data['email']
        assert body['user']['name'] == new_user_data['name']
        assert isinstance(body['accessToken'], str)
        assert isinstance(body['refreshToken'], str)

    @allure.title('Повторная регистрация возвращает 403 и сообщение User already exists')
    def test_register_existing_user(self, new_user_data):
        # первый раз регистрируем пользователя успешно
        first_response = register_user(new_user_data)
        assert first_response.status_code == 200
        # повторяем регистрацию с теми же данными
        response = register_user(new_user_data)
        # проверяем ошибку повторной регистрации
        assert response.status_code == 403
        body = response.json()
        assert body['success'] is False
        assert body['message'] == MSG_USER_EXISTS

    @allure.title('Регистрация без поля {missing_field} возвращает 403')
    @pytest.mark.parametrize('missing_field', ['email', 'password', 'name'])
    def test_register_missing_field_returns_403(self, user_data, missing_field):
        # убираем одно обязательное поле из payload
        payload = user_data.copy()
        del payload[missing_field]
        # отправляем неполные данные
        response = register_user(payload)
        # проверяем статус и сообщение об обязательных полях
        assert response.status_code == 403
        assert response.json()['message'] == MSG_REQUIRED_FIELDS


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Авторизация пользователя')
class TestLogin:

    @allure.title('Успешный логин возвращает 200 и данные пользователя')
    def test_login_success(self, user):
        user_data, _token = user
        # отправляем корректные данные для входа
        response = login_user(user_data)
        # проверяем статус и тело ответа
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['email'] == user_data['email']
        assert body['user']['name'] == user_data['name']

    @allure.title('Логин с неверным паролем возвращает 401')
    def test_login_wrong_password(self, user):
        user_data, _token = user
        # используем существующий email и неверный пароль
        payload = {
            'email': user_data['email'],
            'password': 'wrong-password',
        }
        # отправляем запрос с неверными данными
        response = login_user(payload)
        # проверяем ошибку авторизации
        assert response.status_code == 401
        body = response.json()
        assert body['success'] is False
        assert body['message'] == MSG_WRONG_CREDENTIALS


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Изменение данных пользователя')
class TestUpdateUser:

    @allure.title('Изменение email с авторизацией возвращает обновлённые данные')
    def test_update_email_with_auth(self, user):
        user_data, token = user
        # готовим новый email
        new_email = generate_email()
        # отправляем изменение с токеном
        response = update_user({'email': new_email}, token)
        # проверяем обновлённое email и сохранённое имя
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['email'] == new_email
        assert body['user']['name'] == user_data['name']

    @allure.title('Изменение name с авторизацией возвращает обновлённые данные')
    def test_update_name_with_auth(self, user):
        user_data, token = user
        # отправляем новое имя с токеном
        response = update_user({'name': UPDATED_NAME}, token)
        # проверяем обновлённое имя
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['name'] == UPDATED_NAME
        assert body['user']['email'] == user_data['email']

    @allure.title('Изменение email без авторизации возвращает 401')
    def test_update_email_without_auth(self):
        # отправляем изменение email без токена
        response = update_user({'email': generate_email()})
        # проверяем ошибку отсутствия авторизации
        assert response.status_code == 401
        assert response.json()['message'] == MSG_UNAUTHORIZED

    @allure.title('Изменение name без авторизации возвращает 401')
    def test_update_name_without_auth(self):
        # отправляем изменение имени без токена
        response = update_user({'name': UPDATED_NAME})
        # проверяем ошибку отсутствия авторизации
        assert response.status_code == 401
        assert response.json()['message'] == MSG_UNAUTHORIZED
