# listings/admin.py

from django.contrib import admin
from .models import Listing, ListingImage, Review

class ListingImageInline(admin.TabularInline):
    """
    Дозволяє додавати/редагувати додаткові зображення (ListingImage)
    безпосередньо на сторінці редагування оголошення (Listing).
    """
    model = ListingImage
    extra = 1 # Кількість порожніх форм для додавання за замовчуванням

class ReviewInline(admin.TabularInline):
    """
    Дозволяє переглядати відгуки (Review) на сторінці редагування оголошення.
    """
    model = Review
    extra = 0 # Не показувати порожні форми для додавання відгуків тут
    readonly_fields = ('tenant', 'rating', 'comment', 'created_at') # Робимо поля тільки для читання
    can_delete = False # Забороняємо видалення відгуків звідси

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    """
    Налаштування відображення моделі Listing в адмін-панелі Django.
    """
    list_display = (
        'title',
        'owner',
        'location_city',
        'price',
        'rooms',
        'housing_type',
        'is_active',
        'created_at'
    )
    list_filter = (
        'is_active',
        'housing_type',
        'location_city',
        'owner',
        'created_at'
    )
    search_fields = (
        'title',
        'description',
        'location_city',
        'owner__username'
    )
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    # Додаємо можливість редагувати зображення та переглядати відгуки на цій же сторінці
    inlines = [ListingImageInline, ReviewInline]

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """
    Налаштування відображення моделі Review в адмін-панелі Django.
    """
    list_display = (
        'listing',
        'tenant',
        'rating',
        'created_at'
    )
    list_filter = (
        'rating',
        'created_at',
        'listing__location_city'
    )
    search_fields = (
        'listing__title',
        'tenant__username',
        'comment'
    )
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

# ListingImage реєструється через ListingImageInline, тому окрема реєстрація не потрібна,
# але можна додати, якщо потрібен окремий доступ.
# @admin.register(ListingImage)
# class ListingImageAdmin(admin.ModelAdmin):
#     list_display = ('listing', 'image')
#     search_fields = ('listing__title',)