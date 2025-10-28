# listings/urls.py

from django.urls import path
from .views import (
    ListingListView,      # Список оголошень
    ListingDetailView,    # Детальна сторінка оголошення
    ListingCreateView,    # Створення оголошення
    ListingUpdateView,    # Редагування оголошення
    ListingDeleteView     # Видалення оголошення
)

# Префікс для всіх цих URL: '/listings/' (визначається у головному urls.py)
urlpatterns = [
    # --- URL для Списку Оголошень ---
    # /listings/
    # Methods: GET
    #   Параметри (Query Params):
    #     - q (str): Ключове слово для пошуку в заголовку/описі.
    #     - location_city (str): Місто для фільтрації.
    #     - min_price (decimal): Мінімальна ціна.
    #     - max_price (decimal): Максимальна ціна.
    #     - min_rooms (int): Мінімальна кількість кімнат.
    #     - max_rooms (int): Максимальна кількість кімнат.
    #     - housing_type (list[str]): Список типів житла для фільтрації.
    #     - start_date (date YYYY-MM-DD): Дата заїзду для перевірки доступності.
    #     - end_date (date YYYY-MM-DD): Дата виїзду для перевірки доступності.
    #     - long_term ('on'|None): Прапорець пошуку на довгий період.
    #     - sort (str): Поле для сортування ('price', '-price', 'created_at', '-created_at').
    #     - page (int): Номер сторінки для пагінації.
    #   Дія: Відображає список активних оголошень з урахуванням фільтрів, сортування та пагінації.
    path('', ListingListView.as_view(), name='listing_list'),

    # --- URL для Створення Оголошення ---
    # /listings/create/
    # Methods: GET, POST
    #   GET: Відображає порожню форму для створення оголошення.
    #   POST: Обробляє дані форми, створює нове оголошення та перенаправляє на 'listing_list'.
    #   Доступ: Тільки для залогінених користувачів з роллю 'landlord'.
    path('create/', ListingCreateView.as_view(), name='listing_create'),

    # --- URL для Детальної Сторінки Оголошення ---
    # /listings/<int:pk>/
    # Methods: GET, POST
    #   GET: Відображає детальну інформацію про оголошення з ID=pk, форму бронювання та форму відгуку.
    #   POST:
    #     - Якщо надіслано 'submit_booking': Обробляє дані форми бронювання, створює Booking.
    #     - Якщо надіслано 'submit_review': Обробляє дані форми відгуку, створює Review (з валідацією).
    #   <int:pk> - ID оголошення.
    path('<int:pk>/', ListingDetailView.as_view(), name='listing_detail'),

    # --- URL для Редагування Оголошення ---
    # /listings/<int:pk>/edit/
    # Methods: GET, POST
    #   GET: Відображає форму, заповнену даними оголошення з ID=pk.
    #   POST: Обробляє дані форми, оновлює оголошення та перенаправляє на 'my_listings'.
    #   Доступ: Тільки для власника цього оголошення (з роллю 'landlord').
    #   <int:pk> - ID оголошення.
    path('<int:pk>/edit/', ListingUpdateView.as_view(), name='listing_update'),

    # --- URL для Видалення Оголошення ---
    # /listings/<int:pk>/delete/
    # Methods: GET, POST
    #   GET: Відображає сторінку підтвердження видалення оголошення з ID=pk.
    #   POST: Видаляє оголошення та перенаправляє на 'my_listings'.
    #   Доступ: Тільки для власника цього оголошення (з роллю 'landlord').
    #   <int:pk> - ID оголошення.
    path('<int:pk>/delete/', ListingDeleteView.as_view(), name='listing_delete'),
]