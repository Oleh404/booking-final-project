# bookings/urls.py

from django.urls import path
from .views import (
    TenantBookingListView,      # Список бронювань для орендаря
    LandlordBookingListView,    # Список запитів для орендодавця
    update_booking_status,      # Обробник кнопок "Прийняти"/"Відхилити"
    cancel_booking              # Обробник кнопки "Скасувати"
)

# Префікс для всіх цих URL: '/bookings/' (визначається у головному urls.py)
urlpatterns = [
    # /bookings/my-bookings/
    # Сторінка "Мої Бронювання" для поточного користувача (орендаря).
    path('my-bookings/', TenantBookingListView.as_view(), name='my_bookings'),

    # /bookings/landlord-bookings/
    # Сторінка "Запити на Бронювання" для поточного користувача (орендодавця).
    path('landlord-bookings/', LandlordBookingListView.as_view(), name='landlord_bookings'),

    # /bookings/<int:pk>/status/<str:status>/
    # Ендпоінт для орендодавця для зміни статусу бронювання (POST-запит).
    # <int:pk> - ID бронювання
    # <str:status> - 'confirm' або 'reject'
    path('<int:pk>/status/<str:status>/', update_booking_status, name='update_booking_status'),

    # /bookings/<int:pk>/cancel/
    # Ендпоінт для орендаря для скасування бронювання (POST-запит).
    # <int:pk> - ID бронювання
    path('<int:pk>/cancel/', cancel_booking, name='cancel_booking'),
]