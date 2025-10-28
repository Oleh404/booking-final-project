# bookings/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.decorators.http import require_POST
from datetime import date

from .models import Booking

class TenantBookingListView(LoginRequiredMixin, ListView):
    """
    Відображає сторінку "Мої Бронювання" для поточного залогіненого користувача.

    Показує список усіх бронювань, зроблених цим користувачем,
    відсортованих від найновіших до найстаріших.
    Використовує шаблон 'bookings/tenant_bookings.html'.
    Доступно лише для залогінених користувачів.
    """
    model = Booking
    template_name = 'bookings/tenant_bookings.html'
    context_object_name = 'bookings' # Ім'я змінної у шаблоні

    def get_queryset(self):
        """
        Повертає QuerySet бронювань лише для поточного користувача.
        """
        return Booking.objects.filter(tenant=self.request.user).order_by('-created_at')

class LandlordBookingListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """
    Відображає сторінку "Запити на Бронювання" для поточного користувача-орендодавця.

    Показує список усіх запитів на бронювання для оголошень, що належать
    цьому користувачеві.
    Використовує шаблон 'bookings/landlord_bookings.html'.
    Доступно лише для користувачів з роллю 'landlord'.
    """
    model = Booking
    template_name = 'bookings/landlord_bookings.html'
    context_object_name = 'bookings'

    def test_func(self) -> bool:
        """
        Перевіряє, чи є поточний користувач орендодавцем (Landlord).
        """
        return self.request.user.is_landlord()

    def get_queryset(self):
        """
        Повертає QuerySet запитів лише для оголошень поточного орендодавця.
        """
        # `listing__owner` дозволяє фільтрувати через зв'язану модель Listing
        return Booking.objects.filter(listing__owner=self.request.user).order_by('-created_at')

@login_required
@require_POST # Дозволяє лише POST-запити
def update_booking_status(request, pk: int, status: str):
    """
    Обробляє запит від орендодавця на зміну статусу бронювання (підтвердити/відхилити).

    Args:
        request: Об'єкт HttpRequest.
        pk: ID бронювання, статус якого потрібно змінити.
        status: Новий статус ('confirm' або 'reject').

    Returns:
        HttpResponseRedirect: Перенаправляє на сторінку 'landlord_bookings'.
    """
    booking = get_object_or_404(Booking, pk=pk)

    # Перевірка безпеки: чи є поточний користувач власником оголошення?
    if request.user != booking.listing.owner:
        messages.error(request, 'У вас немає прав на цю дію.')
        return redirect('home')

    # Оновлюємо статус, якщо він 'pending'
    if booking.status == 'pending':
        if status == 'confirm':
            booking.status = 'confirmed'
            messages.success(request, f'Бронювання для "{booking.listing.title}" підтверджено.')
        elif status == 'reject':
            booking.status = 'rejected'
            messages.success(request, f'Бронювання для "{booking.listing.title}" відхилено.')
        booking.save()
    else:
        messages.warning(request, 'Статус цього бронювання вже було змінено.')

    return redirect('landlord_bookings')

@login_required
@require_POST # Дозволяє лише POST-запити
def cancel_booking(request, pk: int):
    """
    Обробляє запит від орендаря на скасування свого бронювання.

    Args:
        request: Об'єкт HttpRequest.
        pk: ID бронювання, яке потрібно скасувати.

    Returns:
        HttpResponseRedirect: Перенаправляє на сторінку 'my_bookings'.
    """
    booking = get_object_or_404(Booking, pk=pk)

    # Перевірка безпеки: чи є поточний користувач орендарем цього бронювання?
    if request.user != booking.tenant:
        messages.error(request, 'У вас немає прав на цю дію.')
        return redirect('home')

    # Використовуємо метод моделі для перевірки, чи можна скасувати
    if booking.is_cancellable:
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Бронювання було успішно скасовано.')
    else:
        messages.error(request, 'Це бронювання вже неможливо скасувати (можливо, дата заїзду занадто близька або вже минула).')

    return redirect('my_bookings')