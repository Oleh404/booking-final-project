# listings/forms.py

from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    """
    Форма для створення нового відгуку (рейтингу та коментаря).

    Використовується на сторінці деталей оголошення ('listing_detail').
    """
    class Meta:
        model = Review
        # Поля, які користувач заповнює
        fields = ['rating', 'comment']
        widgets = {
            # Для поля 'rating' використовується кастомний рендеринг у HTML
            # для створення інтерактивних зірок, тому тут стандартний RadioSelect.
            'rating': forms.RadioSelect,
            # Додаємо клас Bootstrap та вказуємо кількість рядків для поля коментаря.
            'comment': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }