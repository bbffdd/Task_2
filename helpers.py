import uuid

from data import TEST_NAME, TEST_PASSWORD


def generate_email():
    return f'ivan.petrov.{uuid.uuid4().hex[:10]}@yandex.ru'




def generate_user_data():
    return {
        'email': generate_email(),
        'password': TEST_PASSWORD,
        'name': TEST_NAME,
    }
