import uuid

from data import TEST_PASSWORD


def generate_email():
    return f'ivan.petrov.{uuid.uuid4().hex[:10]}@yandex.ru'


def generate_name():
    return 'Иван Петров'


def generate_user_data():
    return {
        'email': generate_email(),
        'password': TEST_PASSWORD,
        'name': generate_name(),
    }
