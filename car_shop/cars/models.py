from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User

class Brand(models.Model):
    name = models.CharField(max_length=50, verbose_name="Марка")
    country = models.CharField(max_length=50, verbose_name="Страна")
    
    def __str__(self):
        return f"{self.name} ({self.country})"
    
    class Meta:
        verbose_name = "Марка"
        verbose_name_plural = "Марки"

class Car(models.Model):
    BODY_CHOICES = [
        ('sedan', 'Седан'),
        ('hatchback', 'Хэтчбек'),
        ('universal', 'Универсал'),
        ('coupe', 'Купе'),
        ('cabriolet', 'Кабриолет'),
        ('suv', 'Внедорожник'),
        ('minivan', 'Минивэн'),
        ('pickup', 'Пикап'),
    ]
    
    TRANSMISSION_CHOICES = [
        ('auto', 'Автомат'),
        ('manual', 'Механика'),
    ]
    
    ORIGIN_CHOICES = [
        ('domestic', 'Отечественная'),
        ('foreign', 'Иномарка'),
    ]
    
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, verbose_name="Марка")
    model = models.CharField(max_length=100, verbose_name="Модель")
    year = models.IntegerField(
        verbose_name="Год выпуска",
        validators=[MinValueValidator(1900), MaxValueValidator(2024)]
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    mileage = models.IntegerField(verbose_name="Пробег (км)")
    body_type = models.CharField(max_length=20, choices=BODY_CHOICES, default='sedan', verbose_name="Тип кузова")
    color = models.CharField(max_length=30, verbose_name="Цвет")
    engine_volume = models.FloatField(verbose_name="Объем двигателя (л)")
    transmission = models.CharField(max_length=20, choices=TRANSMISSION_CHOICES, verbose_name="Коробка передач")
    origin = models.CharField(max_length=10, choices=ORIGIN_CHOICES, default='foreign', verbose_name="Происхождение")
    description = models.TextField(verbose_name="Описание")
    image = models.ImageField(
        upload_to='cars/',
        verbose_name="Фото автомобиля",
        blank=True,
        null=True
    )
    is_sold = models.BooleanField(default=False, verbose_name="Продано")
    discount = models.PositiveIntegerField(
        default=0,
        validators=[MaxValueValidator(100)],
        verbose_name="Скидка (%)"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")
    
    def final_price(self):
        """Рассчитать цену со скидкой"""
        if self.discount > 0:
            return round(float(self.price) * (100 - self.discount) / 100, 2)
        return self.price
    
    def average_rating(self):
        """Средний рейтинг по опубликованным отзывам"""
        reviews = self.reviews.filter(status='approved')
        if reviews.exists():
            return round(reviews.aggregate(models.Avg('rating'))['rating__avg'], 1)
        return 0
    
    def reviews_count(self):
        """Количество опубликованных отзывов"""
        return self.reviews.filter(status='approved').count()
    
    def __str__(self):
        return f"{self.brand.name} {self.model} ({self.year})"
    
    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"
        ordering = ['-created_at']


class CarReview(models.Model):
    """Отзывы об автомобилях"""
    STATUS_CHOICES = [
        ('pending', 'На обработке'),
        ('approved', 'Опубликован'),
        ('blocked', 'Заблокирован'),
    ]
    
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='reviews', verbose_name="Автомобиль")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    rating = models.IntegerField(
        verbose_name="Оценка",
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        choices=[(i, f"{'★' * i}{'☆' * (5-i)}") for i in range(1, 6)]
    )
    text = models.TextField(verbose_name="Текст отзыва")
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default='pending', 
        verbose_name="Статус"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    def __str__(self):
        return f"Отзыв от {self.user.username} на {self.car}"
    
    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ['-created_at']