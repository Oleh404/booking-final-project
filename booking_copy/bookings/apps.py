# bookings/apps.py

from django.apps import AppConfig

class BookingsConfig(AppConfig):
    """
    Конфігурація для додатку 'bookings'.

    Встановлює тип автоматичного первинного ключа та ім'я додатку.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'bookings'