"""
WSGI конфігурація для проєкту 'booking_copy'.

Вказує WSGI-сумісний веб-сервер на точку входу (application)
для синхронної обробки запитів.

Для отримання додаткової інформації про цей файл дивіться:
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

# Встановлює змінну середовища для вказівки на файл налаштувань.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'booking_copy.settings')

# Отримує WSGI-додаток.
application = get_wsgi_application()
