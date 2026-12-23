import allure

from api import Api
from data import (
    MSG_INGREDIENTS_REQUIRED,
    MSG_INVALID_INGREDIENTS,
    MSG_UNAUTHORIZED,
)


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Создание заказа')
class TestCreateOrder:

    @allure.story('Позитивный сценарий')
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title('Создание заказа с авторизацией и ингредиентами возвращает 200')
    @allure.description('Проверка: живой заказ с ингредиентами создаётся, возвращаются 200 и номер заказа.')
    def test_create_order_with_auth_and_ingredients(self, user, ingredient_ids):
        _user_data, token = user
        assert token
        # отправляем живой запрос с токеном авторизации
        response = Api.create_order({'ingredients': ingredient_ids}, token)
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert isinstance(body['name'], str)
        assert isinstance(body['order']['number'], int)

    @allure.story('Позитивный сценарий')
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title('Создание заказа без авторизации и с ингредиентами возвращает 200')
    @allure.description('Проверка: живой заказ без авторизации создаётся, возвращаются 200 и номер заказа.')
    def test_create_order_without_auth_and_ingredients(self, ingredient_ids):
        # отправляем живой запрос без заголовка авторизации
        response = Api.create_order({'ingredients': ingredient_ids})
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert isinstance(body['name'], str)
        assert isinstance(body['order']['number'], int)

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Создание заказа без ингредиентов возвращает 400')
    @allure.description('Проверка: заказ без ингредиентов возвращает 400 и сообщение об ошибке.')
    def test_create_order_without_ingredients(self, user):
        _user_data, token = user
        # отправляем пустой payload к живому стенду
        response = Api.create_order({}, token)
        # проверяем ошибку отсутствия ингредиентов
        assert response.status_code == 400
        assert response.json()['message'] == MSG_INGREDIENTS_REQUIRED

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Создание заказа с неверным хешем возвращает 400')
    @allure.description('Проверка: заказ с неверным хешем ингредиента возвращает 400 и сообщение об ошибке.')
    def test_create_order_with_invalid_hash(self, user):
        _user_data, token = user
        # передаём несуществующий идентификатор ингредиента
        response = Api.create_order({'ingredients': ['invalid_hash']}, token)
        # проверяем ошибку неверного хеша
        assert response.status_code == 400
        assert response.json()['message'] == MSG_INVALID_INGREDIENTS


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Получение заказов пользователя')
class TestGetOrders:

    @allure.story('Позитивный сценарий')
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.title('Получение заказов с авторизацией возвращает 200 и структуру списка')
    @allure.description('Проверка: авторизованный пользователь получает список заказов со статусом 200 и полями orders, total, totalToday.')
    def test_get_user_orders_with_auth(self, user):
        _user_data, token = user
        # запрашиваем персональную ленту с токеном
        response = Api.get_user_orders(token)
        # проверяем статус и поля списка заказов
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert isinstance(body['orders'], list)
        assert isinstance(body['total'], int)
        assert isinstance(body['totalToday'], int)

    @allure.story('Негативный сценарий')
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title('Получение заказов без авторизации возвращает 401')
    @allure.description('Проверка: неавторизованный запрос возвращает 401 и сообщение об ошибке.')
    def test_get_user_orders_without_auth(self):
        # запрашиваем ленту без токена
        response = Api.get_user_orders()
        # проверяем ошибку отсутствия авторизации
        assert response.status_code == 401
        assert response.json()['message'] == MSG_UNAUTHORIZED

