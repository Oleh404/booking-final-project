# users/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser # Імпортуємо кастомну модель

class CustomUserCreationForm(UserCreationForm):
    """
    Кастомна форма для реєстрації нових користувачів.

    Наслідує стандартну UserCreationForm і додає поле 'role',
    а також робить поля 'email', 'first_name', 'last_name' обов'язковими.
    """
    # Додаємо поле 'role' до форми
    role = forms.ChoiceField(
        choices=CustomUser.ROLE_CHOICES, # Використовуємо варіанти з моделі
        required=True,                   # Поле обов'язкове
        label="Я реєструюся як:"         # Текст мітки для поля
    )

    class Meta(UserCreationForm.Meta):
        """
        Мета-клас для налаштування форми.
        """
        model = CustomUser # Вказуємо, що форма працює з моделлю CustomUser
        # Вказуємо поля, які будуть включені у форму, додаючи наші кастомні
        fields = UserCreationForm.Meta.fields + ('email', 'first_name', 'last_name', 'role',)

    def __init__(self, *args, **kwargs):
        """
        Ініціалізація форми.

        Робить поля 'email', 'first_name', 'last_name' обов'язковими.
        """
        super().__init__(*args, **kwargs)
        # Звертаємось до словника полів форми та встановлюємо required=True
        self.fields['email'].required = True
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True