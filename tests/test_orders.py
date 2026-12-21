from unittest.mock import Mock, patch

import allure

from api import create_order, get_user_orders
from data import (
    BASE_URL,
    MSG_INGREDIENTS_REQUIRED,
    MSG_INVALID_INGREDIENTS,
    MSG_UNAUTHORIZED,
    MOCK_ANONYMOUS_ORDER_NUMBER,
    MOCK_INGREDIENT_IDS,
    MOCK_ORDER_NUMBER,
)


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Создание заказа')
class TestCreateOrder:

    @allure.title('Мок: создание заказа с авторизацией обрабатывает ответ клиента')
    def test_mocked_client_logic_create_order_with_auth(self, user):
        _user_data, token = user
        # готовим ответ мока; проверяется только логика клиента
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'success': True,
            'order': {'number': MOCK_ORDER_NUMBER},
        }
        # подменяем HTTP-запрос, чтобы не создавать реальный заказ
        with patch('api.requests.post', return_value=mock_response) as mock_post:
            response = create_order({'ingredients': MOCK_INGREDIENT_IDS}, token)
        # проверяем ответ мока и параметры запроса
        assert response.status_code == 200
        assert response.json()['success'] is True
        assert response.json()['order']['number'] == MOCK_ORDER_NUMBER
        mock_post.assert_called_once_with(
            f'{BASE_URL}/orders',
            json={'ingredients': MOCK_INGREDIENT_IDS},
            headers={'Authorization': token},
            timeout=60,
        )

    @allure.title('Мок: создание заказа без авторизации обрабатывает ответ клиента')
    def test_mocked_client_logic_create_order_without_auth(self):
        # готовим произвольный ответ мока; он не доказывает поведение живого стенда
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'success': True,
            'order': {'number': MOCK_ANONYMOUS_ORDER_NUMBER},
        }
        # подменяем запрос и проверяем только формирование запроса клиентом
        with patch('api.requests.post', return_value=mock_response) as mock_post:
            response = create_order({'ingredients': MOCK_INGREDIENT_IDS})
        # проверяем ответ мока и отсутствие заголовка авторизации
        assert response.status_code == 200
        assert response.json()['success'] is True
        assert response.json()['order']['number'] == MOCK_ANONYMOUS_ORDER_NUMBER
        mock_post.assert_called_once_with(
            f'{BASE_URL}/orders',
            json={'ingredients': MOCK_INGREDIENT_IDS},
            headers={},
            timeout=60,
        )

    @allure.title('Создание заказа без ингредиентов возвращает 400')
    def test_create_order_without_ingredients(self, user):
        _user_data, token = user
        # отправляем пустой payload к живому стенду
        response = create_order({}, token)
        # проверяем ошибку отсутствия ингредиентов
        assert response.status_code == 400
        assert response.json()['message'] == MSG_INGREDIENTS_REQUIRED

    @allure.title('Создание заказа с неверным хешем возвращает 400')
    def test_create_order_with_invalid_hash(self, user):
        _user_data, token = user
        # передаём несуществующий идентификатор ингредиента
        response = create_order({'ingredients': ['invalid_hash']}, token)
        # проверяем ошибку неверного хеша
        assert response.status_code == 400
        assert response.json()['message'] == MSG_INVALID_INGREDIENTS


@allure.epic('API тестирование Stellar Burgers')
@allure.feature('Получение заказов пользователя')
class TestGetOrders:

    @allure.title('Получение заказов с авторизацией возвращает 200 и структуру списка')
    def test_get_user_orders_with_auth(self, user):
        _user_data, token = user
        # запрашиваем персональную ленту с токеном
        response = get_user_orders(token)
        # проверяем статус и поля списка заказов
        assert response.status_code == 200
        body = response.json()
        assert body['success'] is True
        assert isinstance(body['orders'], list)
        assert isinstance(body['total'], int)
        assert isinstance(body['totalToday'], int)

    @allure.title('Получение заказов без авторизации возвращает 401')
    def test_get_user_orders_without_auth(self):
        # запрашиваем ленту без токена
        response = get_user_orders()
        # проверяем ошибку отсутствия авторизации
        assert response.status_code == 401
        assert response.json()['message'] == MSG_UNAUTHORIZED
