"""
ASGI конфігурація для проєкту 'booking_copy'.

Вказує ASGI-сумісний веб-сервер на точку входу (application)
для асинхронної обробки запитів.

Для отримання додаткової інформації про цей файл дивіться:
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'booking_copy.settings')

application = get_asgi_application()
