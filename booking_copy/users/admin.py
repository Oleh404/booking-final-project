# users/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser
from .forms import CustomUserCreationForm # Імпортуємо форму реєстрації

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """
    Налаштування відображення кастомної моделі користувача (CustomUser)
    в адмін-панелі Django.

    Наслідує стандартний UserAdmin і додає поле 'role'.
    """
    # Форма, яка використовується для створення користувача в адмінці
    add_form = CustomUserCreationForm
    # Форма, яка використовується для редагування користувача в адмінці
    # (Використовуємо стандартну, але можна створити кастомну `CustomUserChangeForm`)
    # form = CustomUserChangeForm

    # Додаємо 'role' до списку полів, що відображаються у списку користувачів
    list_display = UserAdmin.list_display + ('role',)
    # Додаємо 'role' до полів, за якими можна фільтрувати
    list_filter = UserAdmin.list_filter + ('role',)
    # Додаємо 'role' до полів, які відображаються на сторінці редагування
    fieldsets = UserAdmin.fieldsets + (
        ('Додаткова інформація', {'fields': ('role',)}),
    )
    # Додаємо 'role' до полів, які відображаються на сторінці створення
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('role', 'email', 'first_name', 'last_name')}),
    )