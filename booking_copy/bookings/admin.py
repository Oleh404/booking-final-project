# bookings/admin.py

from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """
    Налаштування відображення моделі Booking в адмін-панелі Django.

    Дозволяє зручно переглядати та керувати записами бронювань.
    """
    list_display = (
        'listing',          # Оголошення, яке бронюють
        'tenant',           # Орендар
        'start_date',       # Дата заїзду
        'end_date',         # Дата виїзду
        'status',           # Поточний статус (pending, confirmed, etc.)
        'created_at'        # Коли було створено запит
    )
    list_filter = (
        'status',           # Фільтр за статусом
        'listing__owner',   # Фільтр за власником оголошення
        'created_at',       # Фільтр за датою створення
    )
    search_fields = (
        'listing__title',   # Пошук за назвою оголошення
        'tenant__username', # Пошук за іменем орендаря
        'contact_info',     # Пошук за контактною інформацією
    )
    date_hierarchy = 'created_at' # Навігація за датою
    ordering = ('-created_at',)  # Сортування за замовчуванням