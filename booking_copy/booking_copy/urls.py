"""
Головна конфігурація URL-адрес для проєкту 'booking_copy'.

Список `urlpatterns` маршрутизує URL-адреси до відповідних Views.
Для отримання додаткової інформації дивіться:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/

Приклади:
Функціональні Views:
    1. Додайте імпорт:  from my_app import views
    2. Додайте URL до urlpatterns:  path('', views.home, name='home')
Класові Views:
    1. Додайте імпорт:  from other_app.views import Home
    2. Додайте URL до urlpatterns:  path('', Home.as_view(), name='home')
Включення іншого URLconf:
    1. Імпортуйте функцію include(): from django.urls import include, path
    2. Додайте URL до urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from listings.views import HomeView

from django.conf import settings
from django.conf.urls.static import static
from listings.views import MyListingListView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('listings/', include('listings.urls')),
    path('accounts/', include('users.urls')),

    path('bookings/', include('bookings.urls')),

    # Сторінка "Мої об'єкти" для Landlord'а
    path('my_listings/', MyListingListView.as_view(), name='my_listings'),

    path('admin/', admin.site.urls),
]

# Цей блок дозволяє бачити завантажені зображення при запуску через runserver.
# В продакшені це налаштовується на рівні веб-сервера (Nginx/Apache).
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)