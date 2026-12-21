import uuid

from data import TEST_PASSWORD


def generate_email():
    return f'task2-{uuid.uuid4().hex[:10]}@yandex.ru'


def generate_name():
    return f'Task2User{uuid.uuid4().hex[:8]}'


def generate_user_data():
    return {
        'email': generate_email(),
        'password': TEST_PASSWORD,
        'name': generate_name(),
    }
