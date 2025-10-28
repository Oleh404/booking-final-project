# users/views.py

from django.urls import reverse_lazy
from django.views import generic
from django.contrib.auth.mixins import LoginRequiredMixin
# Використовуємо вбудований LoginView як базовий клас
from django.contrib.auth import views as auth_views
from django.contrib import messages

# Імпортуємо нашу кастомну форму реєстрації
from .forms import CustomUserCreationForm

class RegisterView(generic.CreateView):
    """
    Обробляє реєстрацію нового користувача.

    GET-запит: Відображає форму реєстрації CustomUserCreationForm
               (шаблон 'users/register.html').
    POST-запит: Валідує дані форми. У разі успіху створює нового
                 користувача та перенаправляє на сторінку входу ('login').
                 У разі помилки показує форму знову з помилками валідації.
    """
    form_class = CustomUserCreationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('login') # URL для перенаправлення після успішної реєстрації

    def form_valid(self, form):
        """Додає повідомлення про успішну реєстрацію."""
        messages.success(self.request, "Акаунт успішно створено! Тепер ви можете увійти.")
        return super().form_valid(form)

class CustomLoginView(auth_views.LoginView):
    """
    Обробляє вхід користувача в систему.

    Наслідує стандартний LoginView, але використовує кастомний шаблон.
    GET-запит: Відображає форму входу (шаблон 'users/login.html').
    POST-запит: Валідує логін/пароль. У разі успіху перенаправляє на
                 LOGIN_REDIRECT_URL (визначено у settings.py). У разі помилки
                 показує форму знову з повідомленням про помилку.
    """
    template_name = 'users/login.html'
    # Можна вказати 'redirect_authenticated_user = True', щоб автоматично
    # перенаправляти залогінених користувачів зі сторінки входу.

class ProfileView(LoginRequiredMixin, generic.TemplateView):
    """
    Відображає сторінку профілю поточного користувача.

    Доступно лише для залогінених користувачів (завдяки LoginRequiredMixin).
    Передає об'єкт 'user' (поточного користувача) до шаблону
    'users/profile.html'.
    """
    template_name = 'users/profile.html'
    # LoginRequiredMixin автоматично обробляє перенаправлення на LOGIN_URL,
    # якщо користувач не залогінений.