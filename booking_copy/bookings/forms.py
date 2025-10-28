# bookings/forms.py

from django import forms
from .models import Booking

class BookingForm(forms.ModelForm):
    """
    Форма для створення нового запиту на бронювання.

    Використовується на сторінці деталей оголошення ('listing_detail').
    Дозволяє користувачеві ввести дати, контактну інформацію та повідомлення.
    """
    class Meta:
        model = Booking
        # Поля, які користувач заповнює на формі
        fields = ['start_date', 'end_date', 'contact_info', 'message']

        # Використовуємо HTML5 віджети для зручного вибору дати у браузері
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        """
        Ініціалізація форми.

        Робить поле 'message' необов'язковим.
        """
        super().__init__(*args, **kwargs)
        self.fields['message'].required = False