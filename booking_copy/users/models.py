# users/models.py

from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    """
    Кастомна модель користувача, що розширює стандартну модель Django User.

    Додає поле 'role' для розрізнення між Орендарями (Tenant) та
    Орендодавцями (Landlord).
    """
    # Варіанти для поля 'role'
    ROLE_CHOICES = (
        ('tenant', 'Орендар (Tenant)'),
        ('landlord', 'Орендодавець (Landlord)'),
    )

    # Поле 'role'
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='tenant', # За замовчуванням усі нові користувачі - орендарі
        verbose_name="Роль" # Назва поля в адмінці та формах
    )

    # Допоміжний метод для перевірок у шаблонах та views
    def is_landlord(self) -> bool:
        """
        Перевіряє, чи є користувач орендодавцем.

        Returns:
            bool: True, якщо роль користувача 'landlord', інакше False.
        """
        return self.role == 'landlord'

    def __str__(self) -> str:
        """
        Рядкове представлення об'єкта CustomUser (зазвичай ім'я користувача).
        """
        return self.username