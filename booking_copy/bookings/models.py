# bookings/models.py

from django.db import models
from users.models import CustomUser
from listings.models import Listing
from datetime import date # Потрібен для is_cancellable

class Booking(models.Model):
    """
    Модель, що представляє запит на бронювання оголошення.

    Зберігає інформацію про те, хто, що, коли хоче забронювати,
    а також статус запиту (очікує, підтверджено, відхилено, скасовано).
    """
    # Можливі статуси бронювання
    STATUS_CHOICES = (
        ('pending', 'Очікує підтвердження'),
        ('confirmed', 'Підтверджено'),
        ('rejected', 'Відхилено'),
        ('cancelled', 'Скасовано орендарем'),
    )

    # Зв'язок з оголошенням (одне оголошення -> багато бронювань)
    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE, # Видалити бронювання, якщо видалено оголошення
        related_name='bookings'   # Як звертатись з боку Listing: listing.bookings.all()
    )
    # Зв'язок з орендарем (один користувач -> багато бронювань)
    tenant = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE, # Видалити бронювання, якщо видалено користувача
        related_name='bookings'   # Як звертатись з боку CustomUser: user.bookings.all()
    )

    # Дати бронювання
    start_date = models.DateField(verbose_name="Дата заїзду")
    end_date = models.DateField(verbose_name="Дата виїзду")

    # Додаткова інформація від орендаря
    message = models.TextField(
        verbose_name="Повідомлення власнику",
        blank=True, # Поле може бути порожнім у формі
        null=True   # Поле може бути NULL у базі даних
    )
    contact_info = models.CharField(
        max_length=255,
        verbose_name="Ваш контакт (телефон або email)"
    )

    # Статус бронювання
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending' # Нове бронювання завжди починається як 'pending'
    )
    # Дата створення запиту (встановлюється автоматично)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """
        Рядкове представлення об'єкта Booking (для адмінки, логів тощо).
        """
        return f"Booking for {self.listing.title} by {self.tenant.username}"

    @property
    def is_cancellable(self) -> bool:
        """
        Властивість, що визначає, чи може орендар скасувати це бронювання.

        Повертає True, якщо:
        1. Статус бронювання 'pending' або 'confirmed'.
        2. Сьогоднішня дата раніше, ніж дата заїзду.

        Returns:
            bool: True, якщо бронювання можна скасувати, інакше False.
        """
        return (self.status == 'pending' or self.status == 'confirmed') and \
               date.today() < self.start_date