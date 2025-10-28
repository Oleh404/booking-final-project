# users/urls.py

from django.urls import path
# Використовуємо вбудований LogoutView
from django.contrib.auth import views as auth_views
# Імпортуємо наші кастомні Views
from .views import RegisterView, ProfileView, CustomLoginView

# Префікс для всіх цих URL: '/accounts/' (визначається у головному urls.py)
urlpatterns = [
    # --- URL для Входу ---
    # /accounts/login/
    # Methods: GET, POST
    #   GET: Відображає форму входу ('users/login.html').
    #   POST: Обробляє дані форми, автентифікує користувача, перенаправляє на LOGIN_REDIRECT_URL.
    path('login/', CustomLoginView.as_view(), name='login'),

    # --- URL для Виходу ---
    # /accounts/logout/
    # Methods: POST (за замовчуванням для LogoutView)
    #   Дія: Виконує вихід користувача, перенаправляє на 'home' (визначено в next_page).
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),

    # --- URL для Реєстрації ---
    # /accounts/register/
    # Methods: GET, POST
    #   GET: Відображає форму реєстрації ('users/register.html').
    #   POST: Обробляє дані форми, створює нового CustomUser, перенаправляє на 'login'.
    path('register/', RegisterView.as_view(), name='register'),

    # --- URL для Сторінки Профілю ---
    # /accounts/profile/
    # Methods: GET
    #   Дія: Відображає інформацію про поточного залогіненого користувача ('users/profile.html').
    #   Доступ: Тільки для залогінених користувачів (через LoginRequiredMixin у View).
    path('profile/', ProfileView.as_view(), name='profile'),
]