from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User
from cars.models import Car


class Promotion(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название акции")
    description = models.TextField(verbose_name="Описание")
    cars = models.ManyToManyField(Car, related_name='promotions', verbose_name="Автомобили")
    discount_percent = models.IntegerField(verbose_name="Процент скидки")
    start_date = models.DateField(verbose_name="Начало акции")
    end_date = models.DateField(verbose_name="Окончание акции")
    is_active = models.BooleanField(default=True, verbose_name="Активна")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = "Акция"
        verbose_name_plural = "Акции"


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('processing', 'В обработке'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Покупатель", null=True, blank=True)
    car = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name="Автомобиль")
    customer_name = models.CharField(max_length=100, verbose_name="Имя")
    customer_email = models.EmailField(verbose_name="Email")
    customer_phone = models.CharField(max_length=20, verbose_name="Телефон")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата заказа")
    notes = models.TextField(blank=True, verbose_name="Примечания")
    
    def __str__(self):
        return f"Заказ #{self.id} - {self.car} - {self.customer_name}"
    
    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-created_at']


class News(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    short_description = models.CharField(max_length=300, verbose_name="Краткое описание")
    content = models.TextField(verbose_name="Полное содержание")
    image = models.ImageField(upload_to='news/', verbose_name="Изображение", blank=True, null=True)
    author = models.CharField(max_length=100, default="Магазин подержанных автомобилей", verbose_name="Автор")
    views = models.IntegerField(default=0, verbose_name="Просмотры")
    is_published = models.BooleanField(default=True, verbose_name="Опубликовано")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата публикации")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = "Новость"
        verbose_name_plural = "Новости"
        ordering = ['-created_at']


class NewsLike(models.Model):
    news = models.ForeignKey(News, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['news', 'user']
        verbose_name = "Лайк"
        verbose_name_plural = "Лайки"


class NewsComment(models.Model):
    news = models.ForeignKey(News, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField(verbose_name="Текст комментария")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_approved = models.BooleanField(default=True, verbose_name="Одобрен")
    
class Feedback(models.Model):
    """Сообщения обратной связи"""
    STATUS_CHOICES = [
        ('new', 'Новое'),
        ('read', 'Прочитано'),
    ]
    
    name = models.CharField(max_length=100, verbose_name="Имя")
    email = models.EmailField(verbose_name="Email")
    message = models.TextField(verbose_name="Сообщение")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='new', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата")
    
    def __str__(self):
        return f"Сообщение от {self.name} ({self.email})"
    
    class Meta:
        verbose_name = "Обратная связь"
        verbose_name_plural = "Обратная связь"
        ordering = ['-created_at']