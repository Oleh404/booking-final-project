# listings/models.py

from django.db import models
from django.urls import reverse
from users.models import CustomUser # Імпортуємо кастомну модель користувача
from django.db.models import Avg   # Для розрахунку середнього рейтингу

class Listing(models.Model):
    """
    Модель, що представляє оголошення про оренду нерухомості.

    Зберігає всю основну інформацію про об'єкт: опис, ціну, розташування,
    тип, фотографії та власника.
    """
    # Варіанти для поля 'Тип житла'
    HOUSING_CHOICES = (
        ('apartment', 'Квартира'),
        ('house', 'Будинок'),
        ('studio', 'Студія'),
        # Можна додати інші типи за потреби
    )

    # Зв'язок з власником (один користувач -> багато оголошень)
    owner = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE, # Видалити оголошення, якщо видалено власника
        related_name='listings'   # Як звертатись з боку CustomUser: user.listings.all()
    )

    # Основні поля оголошення
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    description = models.TextField(verbose_name="Опис")
    location_city = models.CharField(max_length=100, verbose_name="Місто (Німеччина)")
    location_district = models.CharField(
        max_length=100,
        blank=True, # Необов'язкове поле
        null=True,  # Може бути NULL у БД
        verbose_name="Район (опціонально)"
    )
    price = models.DecimalField(
        max_digits=10,        # Максимальна кількість цифр (включно з десятковими)
        decimal_places=2,     # Кількість знаків після коми
        verbose_name="Ціна (EUR / міс.)"
    )
    rooms = models.IntegerField(verbose_name="Кількість кімнат")
    housing_type = models.CharField(
        max_length=20,
        choices=HOUSING_CHOICES,
        verbose_name="Тип житла"
    )

    # Головне зображення (прев'ю)
    main_image = models.ImageField(
        upload_to='listings/main/', # Підпапка у MEDIA_ROOT, куди зберігати
        verbose_name="Головне фото (заголовне)",
        help_text="Це фото буде відображатись у списку оголошень."
    )

    # Статус активності (видиме чи приховане)
    is_active = models.BooleanField(
        default=True,
        verbose_name="Активне (видиме на сайті)"
    )
    # Дата створення (встановлюється автоматично)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Рядкове представлення об'єкта Listing."""
        return self.title

    def get_absolute_url(self):
        """
        Повертає канонічну URL-адресу для цього оголошення.

        Використовується Django у багатьох місцях (напр., після створення/редагування).
        """
        # 'listing_detail' - це name='...' з listings/urls.py
        # kwargs={'pk': self.pk} - передає ID оголошення у URL
        return reverse('listing_detail', kwargs={'pk': self.pk})

    @property
    def average_rating(self) -> str | float:
        """
        Розраховує та повертає середній рейтинг оголошення на основі відгуків.

        Returns:
            float | str: Середній рейтинг (округлений до 1 знаку) або 'Н/Д', якщо відгуків немає.
        """
        # Використовуємо aggregate для розрахунку середнього значення поля 'rating'
        # у всіх пов'язаних об'єктів Review (related_name='reviews').
        avg = self.reviews.all().aggregate(Avg('rating'))['rating__avg']
        if avg is not None:
            return round(avg, 1) # Округлюємо
        return "Н/Д" # Якщо відгуків немає, avg буде None

class ListingImage(models.Model):
    """
    Модель для зберігання додаткових зображень для оголошення.

    Дозволяє прикріпити кілька фотографій до одного Listing.
    """
    # Зв'язок з оголошенням (одне оголошення -> багато зображень)
    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name='images' # Як звертатись з боку Listing: listing.images.all()
    )
    # Поле для самого файлу зображення
    image = models.ImageField(
        upload_to='listings/additional/' # Підпапка у MEDIA_ROOT
    )

    def __str__(self):
        """Рядкове представлення об'єкта ListingImage."""
        return f"Image for {self.listing.title}"


class Review(models.Model):
    """
    Модель, що представляє відгук (рейтинг та коментар) користувача
    про певне оголошення.
    """
    # Зв'язок з оголошенням (одне оголошення -> багато відгуків)
    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name='reviews' # Як звертатись з боку Listing: listing.reviews.all()
    )
    # Зв'язок з користувачем, який залишив відгук (один користувач -> багато відгуків)
    tenant = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='reviews' # Як звертатись з боку CustomUser: user.reviews.all()
    )

    # Рейтинг (від 1 до 5)
    rating = models.IntegerField(
        verbose_name="Рейтинг",
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        null=False, # Обов'язкове поле
        blank=False # Обов'язкове поле
    )
    # Текст відгуку
    comment = models.TextField(verbose_name="Коментар")
    # Дата створення (встановлюється автоматично)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Обмеження: один користувач може залишити лише один відгук
        # на одне конкретне оголошення.
        unique_together = ('listing', 'tenant')
        ordering = ['-created_at'] # За замовчуванням сортуємо від нових до старих

    def __str__(self):
        """Рядкове представлення об'єкта Review."""
        return f"Review by {self.tenant.username} for {self.listing.title}"