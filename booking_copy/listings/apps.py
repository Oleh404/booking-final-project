# listings/apps.py

from django.apps import AppConfig

class ListingsConfig(AppConfig):
    """
    Конфігурація для додатку 'listings'.

    Встановлює тип автоматичного первинного ключа та ім'я додатку.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'listings'