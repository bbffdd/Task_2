import allure
import pytest

from api import Api
from data import (
    MSG_REQUIRED_FIELDS,
    MSG_UNAUTHORIZED,
    MSG_USER_EXISTS,
    MSG_WRONG_CREDENTIALS,
    TEST_PASSWORD,
    UPDATED_NAME,
    UPDATED_PASSWORD,
)
from helpers import generate_email, generate_user_data


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Регистрация пользователя')
class TestRegister:

    @allure.story('Позитивный сценарий')
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title('Регистрация уникального пользователя возвращает 200 и данные пользователя')
    @allure.description('Проверка: уникальный пользователь создаётся, возвращаются 200 и данные пользователя.')
    def test_register_unique_user(self, new_user_data):
        # отправляем данные нового пользователя
        response = Api.register_user(new_user_data)
        # проверяем статус и тело успешного ответа
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['email'] == new_user_data['email']
        assert body['user']['name'] == new_user_data['name']
        assert isinstance(body['accessToken'], str)
        assert isinstance(body['refreshToken'], str)

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Повторная регистрация возвращает 403 и сообщение User already exists')
    @allure.description('Проверка: повторная регистрация возвращает 403 и сообщение User already exists.')
    def test_register_existing_user(self, new_user_data):
        # первый раз регистрируем пользователя успешно
        Api.register_user(new_user_data)
        # повторяем регистрацию с теми же данными
        response = Api.register_user(new_user_data)
        # проверяем ошибку повторной регистрации
        assert response.status_code == 403
        body = response.json()
        assert body['success'] is False
        assert body['message'] == MSG_USER_EXISTS

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Регистрация без поля {missing_field} возвращает 403')
    @allure.description('Проверка: при отсутствии обязательного поля возвращается 403 с сообщением об ошибке.')
    @pytest.mark.parametrize('missing_field', ['email', 'password', 'name'])
    def test_register_missing_field_returns_403(self, missing_field):
        # убираем одно обязательное поле из payload
        payload = generate_user_data()
        del payload[missing_field]
        # отправляем неполные данные
        response = Api.register_user(payload)
        # проверяем статус и сообщение об обязательных полях
        assert response.status_code == 403
        assert response.json()['message'] == MSG_REQUIRED_FIELDS


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Авторизация пользователя')
class TestLogin:

    @allure.story('Позитивный сценарий')
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title('Успешный логин возвращает 200 и данные пользователя')
    @allure.description('Проверка: существующий пользователь авторизуется, возвращаются 200 и данные пользователя.')
    def test_login_success(self, user):
        user_data, token = user
        assert token
        # отправляем корректные данные для входа
        response = Api.login_user(user_data)
        # проверяем статус и тело ответа
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['email'] == user_data['email']
        assert body['user']['name'] == user_data['name']

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Логин с неверным паролем возвращает 401')
    @allure.description('Проверка: неверный пароль возвращает 401 и сообщение об ошибке.')
    def test_login_wrong_password(self, user):
        user_data, token = user
        assert token
        # используем существующий email и неверный пароль
        payload = {
            'email': user_data['email'],
            'password': 'wrong-password',
        }
        # отправляем запрос с неверными данными
        response = Api.login_user(payload)
        # проверяем ошибку авторизации
        assert response.status_code == 401
        body = response.json()
        assert body['success'] is False
        assert body['message'] == MSG_WRONG_CREDENTIALS

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Логин с неверным логином возвращает 401')
    @allure.description('Проверка: несуществующий логин возвращает 401 и сообщение об ошибке.')
    def test_login_wrong_email(self):
        # используем несуществующий email и пароль из тестовых данных
        payload = {
            'email': generate_email(),
            'password': TEST_PASSWORD,
        }
        response = Api.login_user(payload)
        assert response.status_code == 401
        body = response.json()
        assert body['success'] is False
        assert body['message'] == MSG_WRONG_CREDENTIALS


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Изменение данных пользователя')
class TestUpdateUserWithAuth:

    @allure.story('Позитивный сценарий')
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title('Изменение email с авторизацией возвращает обновлённые данные')
    @allure.description('Проверка: авторизованный пользователь может изменить email.')
    def test_update_email_with_auth(self, user):
        user_data, token = user
        # готовим новый email
        new_email = generate_email()
        # отправляем изменение с токеном
        response = Api.update_user({'email': new_email}, token)
        # проверяем обновлённое email и сохранённое имя
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['email'] == new_email
        assert body['user']['name'] == user_data['name']

    @allure.story('Позитивный сценарий')
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title('Изменение name с авторизацией возвращает обновлённые данные')
    @allure.description('Проверка: авторизованный пользователь может изменить name.')
    def test_update_name_with_auth(self, user):
        user_data, token = user
        # отправляем новое имя с токеном
        response = Api.update_user({'name': UPDATED_NAME}, token)
        # проверяем обновлённое имя
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['name'] == UPDATED_NAME
        assert body['user']['email'] == user_data['email']

    @allure.story('Позитивный сценарий')
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title('Изменение password с авторизацией подтверждается повторным логином')
    @allure.description('Проверка: авторизованный пользователь может изменить password, новый логин успешен.')
    def test_update_password_with_auth(self, user):
        user_data, token = user
        # изменяем пароль авторизованного пользователя
        response = Api.update_user({'password': UPDATED_PASSWORD}, token)
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert body['user']['email'] == user_data['email']
        assert body['user']['name'] == user_data['name']
        # пароль действительно изменён, если новый логин успешен
        login_response = Api.login_user({
            'email': user_data['email'],
            'password': UPDATED_PASSWORD,
        })
        assert login_response.status_code == 200
        assert login_response.json()['success'] is True


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Изменение данных пользователя')
class TestUpdateUserWithoutAuth:

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Изменение email без авторизации возвращает 401')
    @allure.description('Проверка: изменение email без авторизации возвращает 401 и сообщение об ошибке.')
    def test_update_email_without_auth(self):
        response = Api.update_user({'email': generate_email()})
        assert response.status_code == 401
        body = response.json()
        assert body['success'] is False
        assert body['message'] == MSG_UNAUTHORIZED

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Изменение password без авторизации возвращает 401')
    @allure.description('Проверка: изменение password без авторизации возвращает 401 и сообщение об ошибке.')
    def test_update_password_without_auth(self):
        response = Api.update_user({'password': UPDATED_PASSWORD})
        assert response.status_code == 401
        body = response.json()
        assert body['success'] is False
        assert body['message'] == MSG_UNAUTHORIZED

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Изменение name без авторизации возвращает 401')
    @allure.description('Проверка: изменение name без авторизации возвращает 401 и сообщение об ошибке.')
    def test_update_name_without_auth(self):
        response = Api.update_user({'name': UPDATED_NAME})
        assert response.status_code == 401
        body = response.json()
        assert body['success'] is False
        assert body['message'] == MSG_UNAUTHORIZED

