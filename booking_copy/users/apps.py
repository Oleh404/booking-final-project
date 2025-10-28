# users/apps.py

from django.apps import AppConfig

class UsersConfig(AppConfig):
    """
    Конфігурація для додатку 'users'.

    Встановлює тип автоматичного первинного ключа та ім'я додатку.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'