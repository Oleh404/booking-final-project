# listings/views.py

from django.db.models import Q, Avg
from django.views.generic import (
    TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.contrib import messages
from datetime import datetime, date

# Імпортуємо моделі та форми з поточного та інших додатків
from .models import Listing, Review
from bookings.models import Booking
from bookings.forms import BookingForm
from .forms import ReviewForm


class HomeView(TemplateView):
    """
    Відображає головну сторінку сайту.

    Включає розширену форму пошуку (місто, дати, кімнати) та
    відображає кілька останніх активних оголошень.
    Використовує шаблон 'home.html'.
    """
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        """
        Додає список останніх оголошень до контексту шаблону.
        """
        context = super().get_context_data(**kwargs)
        # Вибираємо 3 найновіших активних оголошення
        context['latest_listings'] = Listing.objects.filter(is_active=True).order_by('-created_at')[:3]
        return context


class ListingCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """
    Обробляє створення нового оголошення.

    Доступно лише для користувачів з роллю 'landlord'.
    GET-запит: Відображає форму створення ('listings/listing_form.html').
    POST-запит: Валідує та зберігає дані форми, встановлюючи поточного
                 користувача як власника. Перенаправляє на 'listing_list'.
    """
    model = Listing
    template_name = 'listings/listing_form.html'
    # Поля, доступні для заповнення у формі
    fields = [
        'title', 'description', 'location_city', 'location_district',
        'price', 'rooms', 'housing_type', 'main_image', 'is_active'
    ]
    success_url = reverse_lazy('listing_list') # URL для перенаправлення після успіху

    def test_func(self) -> bool:
        """
        Перевіряє, чи має користувач права доступу (є 'landlord').
        Використовується UserPassesTestMixin.
        """
        return self.request.user.is_landlord()

    def form_valid(self, form):
        """
        Автоматично встановлює власника оголошення перед збереженням.
        """
        form.instance.owner = self.request.user
        messages.success(self.request, f'Оголошення "{form.instance.title}" успішно створено!')
        return super().form_valid(form)


class ListingListView(ListView):
    """
    Відображає список оголошень з фільтрацією, сортуванням та пагінацією.

    GET-запит: Обробляє параметри з URL (q, location_city, price, rooms, dates тощо),
               фільтрує активні оголошення, виключає ті, що зайняті на вказані дати,
               сортує результат та передає його у шаблон 'listings/listing_list.html'.
    """
    model = Listing
    template_name = 'listings/listing_list.html'
    context_object_name = 'listings' # Ім'я змінної у шаблоні
    paginate_by = 9                 # Кількість оголошень на сторінці

    def get_queryset(self):
        """
        Формує QuerySet оголошень на основі GET-параметрів запиту.
        """
        queryset = Listing.objects.filter(is_active=True)
        query = self.request.GET # Словник з GET-параметрами

        # --- Фільтрація по Даті (виключення зайнятих) ---
        start_date_str = query.get('start_date')
        end_date_str = query.get('end_date')
        long_term = query.get('long_term')
        excluded_listing_ids = set() # Використовуємо set для унікальності ID

        try:
            # Логіка для "На довгий період"
            if long_term == 'on' and start_date_str:
                s_start = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                # Знаходимо всі підтверджені бронювання, що закінчуються *після* дати заїзду
                overlapping = Booking.objects.filter(
                    status='confirmed', end_date__gte=s_start
                ).values_list('listing_id', flat=True)
                excluded_listing_ids.update(overlapping)

            # Логіка для конкретних дат
            elif start_date_str and end_date_str:
                s_start = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                s_end = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                # Знаходимо підтверджені бронювання, що перетинаються з шуканим періодом
                overlapping = Booking.objects.filter(
                    status='confirmed', start_date__lte=s_end, end_date__gte=s_start
                ).values_list('listing_id', flat=True)
                excluded_listing_ids.update(overlapping)
        except ValueError:
            messages.error(self.request, "Невірний формат дати.") # Обробка помилки дати

        # Виключаємо знайдені ID зі списку
        if excluded_listing_ids:
            queryset = queryset.exclude(pk__in=excluded_listing_ids)

        # --- Інші фільтри (з бічної панелі та головної сторінки) ---
        search_term = query.get('q')
        if search_term:
            queryset = queryset.filter(
                Q(title__icontains=search_term) | Q(description__icontains=search_term)
            )

        location_city = query.get('location_city')
        if location_city:
            queryset = queryset.filter(location_city__icontains=location_city)

        min_price = query.get('min_price')
        if min_price:
            try:
                queryset = queryset.filter(price__gte=float(min_price))
            except ValueError: pass # Ігноруємо нечислові значення

        max_price = query.get('max_price')
        if max_price:
            try:
                queryset = queryset.filter(price__lte=float(max_price))
            except ValueError: pass

        min_rooms = query.get('min_rooms')
        if min_rooms:
            try:
                queryset = queryset.filter(rooms__gte=int(min_rooms))
            except ValueError: pass

        max_rooms = query.get('max_rooms')
        if max_rooms:
            try:
                queryset = queryset.filter(rooms__lte=int(max_rooms))
            except ValueError: pass

        housing_types = query.getlist('housing_type') # getlist для множинного вибору
        if housing_types:
            queryset = queryset.filter(housing_type__in=housing_types)

        # --- Сортування ---
        sort_by = query.get('sort', '-created_at') # За замовчуванням - нові
        valid_sort_fields = ['price', '-price', 'created_at', '-created_at']
        if sort_by in valid_sort_fields:
            queryset = queryset.order_by(sort_by)
        else:
             queryset = queryset.order_by('-created_at') # Безпечне значення за замовчуванням

        return queryset

    def get_context_data(self, **kwargs):
        """
        Додає список типів житла до контексту для відображення у фільтрах.
        """
        context = super().get_context_data(**kwargs)
        # Передаємо choices з моделі Listing у шаблон
        context['listing_type_choices'] = Listing.HOUSING_CHOICES
        # Зберігаємо параметри запиту для пагінації
        context['request_params'] = self.request.GET.urlencode()
        return context


class ListingDetailView(DetailView):
    """
    Відображає детальну сторінку одного оголошення.

    GET-запит: Показує інформацію про оголошення, форму для бронювання,
               форму для відгуку та список існуючих відгуків.
    POST-запит: Обробляє або запит на бронювання ('submit_booking'), або
               запит на залишення відгуку ('submit_review'), виконуючи
               відповідну валідацію.
    Використовує шаблон 'listings/listing_detail.html'.
    """
    model = Listing
    template_name = 'listings/listing_detail.html'
    context_object_name = 'listing' # Ім'я змінної у шаблоні

    def get_context_data(self, **kwargs):
        """
        Додає порожні форми бронювання та відгуку, а також список відгуків
        до контексту шаблону.
        """
        context = super().get_context_data(**kwargs)

        # Додаємо форми, якщо вони ще не були додані (напр., після помилки POST)
        if 'booking_form' not in context:
            context['booking_form'] = BookingForm()
        if 'review_form' not in context:
            context['review_form'] = ReviewForm()

        # Отримуємо всі відгуки для цього оголошення, сортуємо за датою
        context['reviews'] = self.object.reviews.order_by('-created_at')
        return context

    def post(self, request, *args, **kwargs):
        """
        Обробляє POST-запити для форм бронювання та відгуків.
        """
        # Встановлюємо self.object на початку, щоб уникнути AttributeError
        # при повторному рендерингу у випадку помилки.
        self.object = self.get_object()

        # Ініціалізуємо обидві форми
        booking_form = BookingForm()
        review_form = ReviewForm()

        # --- Обробка ФОРМИ БРОНЮВАННЯ ---
        if 'submit_booking' in request.POST:
            if not request.user.is_authenticated:
                # Якщо користувач не увійшов, перенаправляємо на логін
                # з параметром 'next' для повернення сюди після входу.
                return redirect(f"{reverse_lazy('login')}?next={request.path}")

            booking_form = BookingForm(request.POST)
            if booking_form.is_valid():
                booking = booking_form.save(commit=False)
                booking.listing = self.object
                booking.tenant = request.user
                booking.status = 'pending'
                booking.save()
                messages.success(request, 'Ваш запит на бронювання надіслано власнику!')
                return redirect('listing_detail', pk=self.object.pk) # Перезавантажуємо сторінку

        # --- Обробка ФОРМИ ВІДГУКУ ---
        elif 'submit_review' in request.POST:
            if not request.user.is_authenticated:
                return redirect(f"{reverse_lazy('login')}?next={request.path}")

            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                # Перевірка, чи користувач вже залишав відгук
                if Review.objects.filter(listing=self.object, tenant=request.user).exists():
                    messages.error(request, 'Ви вже залишили відгук для цього оголошення.')
                else:
                    # ВАЛІДАЦІЯ: Перевірка завершеного бронювання
                    has_completed_stay = Booking.objects.filter(
                        listing=self.object,
                        tenant=request.user,
                        status='confirmed',
                        end_date__lt=date.today() # Дата виїзду минула
                    ).exists()

                    if has_completed_stay:
                        review = review_form.save(commit=False)
                        review.listing = self.object
                        review.tenant = request.user
                        review.save()
                        messages.success(request, 'Дякуємо за ваш відгук!')
                        return redirect('listing_detail', pk=self.object.pk) # Перезавантажуємо
                    else:
                        messages.error(request, 'Ви можете залишити відгук лише після завершення підтвердженого бронювання.')

        # --- Обробка НЕВАЛІДНОЇ ФОРМИ ---
        # Якщо жодна з форм не була валідною (або сталася інша помилка POST),
        # рендеримо сторінку знову, передаючи форми з помилками.
        context = self.get_context_data(**kwargs)
        context['booking_form'] = booking_form # Передаємо форму (можливо, з помилками)
        context['review_form'] = review_form   # Передаємо форму (можливо, з помилками)
        return self.render_to_response(context)


class MyListingListView(LoginRequiredMixin, ListView):
    """
    Відображає сторінку "Мої Об'єкти" для поточного користувача-орендодавця.

    Показує таблицю оголошень, власником яких є поточний користувач.
    Використовує шаблон 'listings/my_listings.html'.
    Доступно лише для залогінених користувачів.
    """
    model = Listing
    template_name = 'listings/my_listings.html'
    context_object_name = 'listings'
    paginate_by = 10 # Пагінація, якщо оголошень багато

    def get_queryset(self):
        """
        Повертає QuerySet оголошень лише для поточного користувача.
        """
        return Listing.objects.filter(owner=self.request.user).order_by('-created_at')


class ListingUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    Обробляє редагування існуючого оголошення.

    Доступно лише для власника цього оголошення.
    GET-запит: Відображає форму ('listings/listing_form.html'), заповнену
               поточними даними оголошення.
    POST-запит: Валідує та зберігає зміни. Перенаправляє на 'my_listings'.
    """
    model = Listing
    template_name = 'listings/listing_form.html' # Використовуємо той самий шаблон, що й для створення
    fields = [ # Поля, доступні для редагування
        'title', 'description', 'location_city', 'location_district',
        'price', 'rooms', 'housing_type', 'main_image', 'is_active'
    ]
    success_url = reverse_lazy('my_listings')

    def test_func(self) -> bool:
        """
        Перевіряє, чи є поточний користувач власником редагованого оголошення.
        """
        listing = self.get_object() # Отримуємо об'єкт оголошення
        return self.request.user == listing.owner

    def form_valid(self, form):
        """Додає повідомлення про успішне оновлення."""
        messages.success(self.request, f'Оголошення "{form.instance.title}" успішно оновлено!')
        return super().form_valid(form)


class ListingDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    Обробляє видалення оголошення.

    Доступно лише для власника цього оголошення.
    GET-запит: Відображає сторінку підтвердження видалення
               ('listings/listing_confirm_delete.html').
    POST-запит: Видаляє оголошення та перенаправляє на 'my_listings'.
    """
    model = Listing
    template_name = 'listings/listing_confirm_delete.html'
    context_object_name = 'object' # Стандартне ім'я об'єкта для DeleteView
    success_url = reverse_lazy('my_listings')

    def test_func(self) -> bool:
        """
        Перевіряє, чи є поточний користувач власником видалюваного оголошення.
        """
        listing = self.get_object()
        return self.request.user == listing.owner

    def form_valid(self, form):
        """Додає повідомлення про успішне видалення перед перенаправленням."""
        # Ми робимо це тут, бо після super().form_valid об'єкт вже буде видалено.
        messages.success(self.request, f'Оголошення "{self.object.title}" було успішно видалено.')
        return super().form_valid(form)