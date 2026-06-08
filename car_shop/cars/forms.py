from django import forms
from .models import CarReview

class CarFilterForm(forms.Form):
    search = forms.CharField(required=False, label="Поиск")
    body_type = forms.ChoiceField(
        choices=[('', 'Все типы')] + [
            ('sedan', 'Седан'),
            ('hatchback', 'Хэтчбек'),
            ('universal', 'Универсал'),
            ('coupe', 'Купе'),
            ('cabriolet', 'Кабриолет'),
            ('suv', 'Внедорожник'),
            ('minivan', 'Минивэн'),
            ('pickup', 'Пикап'),
        ],
        required=False,
        label="Тип кузова"
    )
    origin = forms.ChoiceField(
        choices=[('', 'Все')] + [
            ('domestic', 'Отечественные'),
            ('foreign', 'Иномарки'),
        ],
        required=False,
        label="Происхождение"
    )
    min_price = forms.IntegerField(required=False, label="Цена от")
    max_price = forms.IntegerField(required=False, label="Цена до")


class CarReviewForm(forms.ModelForm):
    """Форма для отзыва об автомобиле"""
    class Meta:
        model = CarReview
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.RadioSelect(),
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Поделитесь вашим опытом...'
            }),
        }