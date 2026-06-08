from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.utils import timezone
from cars.models import Car, Brand
from .models import Order, Promotion
from .forms import CarAdminForm, BrandAdminForm, PromotionAdminForm, OrderForm
from .forms import NewsForm
from .models import News
from cars.models import CarReview
from .models import Feedback


# Проверка, является ли пользователь администратором
def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.is_staff)

def admin_access_denied(request):
    """Страница ошибки доступа для обычных пользователей"""
    return render(request, 'deals/admin_access_denied.html')

# Страница входа в свою админ-панель
def admin_login(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and (user.is_superuser or user.is_staff):
            login(request, user)
            next_url = request.GET.get('next', '')
            if next_url:
                return redirect(next_url)
            return redirect('admin_dashboard')
        else:
            error = 'Неверные учетные данные или недостаточно прав'
    
    return render(request, 'deals/admin_login.html', {'error': error})


def admin_logout(request):
    logout(request)
    return redirect('admin_login')


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    # Статистика
    total_cars = Car.objects.count()
    sold_cars = Car.objects.filter(is_sold=True).count()
    total_orders = Order.objects.count()
    new_orders = Order.objects.filter(status='new').count()
    active_promotions = Promotion.objects.filter(is_active=True).count()
    pending_reviews = CarReview.objects.filter(status='pending').count()
    pending_reviews = CarReview.objects.filter(status='pending').count()
    
    # Последние заказы
    recent_orders = Order.objects.select_related('car')[:10]
    
    # Найти в файле функцию admin_dashboard и заменить context на:
    context = {
        'total_cars': total_cars,
        'sold_cars': sold_cars,
        'total_orders': total_orders,
        'new_orders': new_orders,
        'active_promotions': active_promotions, 
        'pending_reviews': pending_reviews,
        'recent_orders': recent_orders,
    }
    return render(request, 'deals/admin_dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def admin_orders(request):
    orders = Order.objects.select_related('car').all()
    
    # Фильтрация
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    context = {
        'orders': orders,
        'status_filter': status_filter,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'deals/admin_orders.html', context)


@login_required
@user_passes_test(is_admin)
def admin_order_update(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        notes = request.POST.get('notes', '')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.notes = notes
            order.save()
        return redirect('admin_orders')
    
    return render(request, 'deals/admin_order_update.html', {'order': order})


@login_required
@user_passes_test(is_admin)
def admin_cars(request):
    cars = Car.objects.select_related('brand').all()
    return render(request, 'deals/admin_cars.html', {'cars': cars})


@login_required
@user_passes_test(is_admin)
def admin_car_add(request):
    if request.method == 'POST':
        form = CarAdminForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_cars')
    else:
        form = CarAdminForm()
    
    return render(request, 'deals/admin_car_edit.html', {'form': form, 'title': 'Добавить автомобиль'})


@login_required
@user_passes_test(is_admin)
def admin_car_edit(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    
    if request.method == 'POST':
        form = CarAdminForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            form.save()
            return redirect('admin_cars')
    else:
        form = CarAdminForm(instance=car)
    
    return render(request, 'deals/admin_car_edit.html', {'form': form, 'title': 'Редактировать автомобиль', 'car': car})


@login_required
@user_passes_test(is_admin)
def admin_car_delete(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    if request.method == 'POST':
        car.delete()
        return redirect('admin_cars')
    
    return render(request, 'deals/admin_car_delete.html', {'car': car})


@login_required
@user_passes_test(is_admin)
def admin_brands(request):
    brands = Brand.objects.all()
    return render(request, 'deals/admin_brands.html', {'brands': brands})


@login_required
@user_passes_test(is_admin)
def admin_brand_add(request):
    if request.method == 'POST':
        form = BrandAdminForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_brands')
    else:
        form = BrandAdminForm()
    
    return render(request, 'deals/admin_brand_edit.html', {'form': form, 'title': 'Добавить марку'})


@login_required
@user_passes_test(is_admin)
def admin_brand_edit(request, brand_id):
    brand = get_object_or_404(Brand, id=brand_id)
    
    if request.method == 'POST':
        form = BrandAdminForm(request.POST, instance=brand)
        if form.is_valid():
            form.save()
            return redirect('admin_brands')
    else:
        form = BrandAdminForm(instance=brand)
    
    return render(request, 'deals/admin_brand_edit.html', {'form': form, 'title': 'Редактировать марку', 'brand': brand})


@login_required
@user_passes_test(is_admin)
def admin_brand_delete(request, brand_id):
    brand = get_object_or_404(Brand, id=brand_id)
    if request.method == 'POST':
        brand.delete()
        return redirect('admin_brands')
    
    return render(request, 'deals/admin_brand_delete.html', {'brand': brand})


@login_required
@user_passes_test(is_admin)
def admin_promotions(request):
    promotions = Promotion.objects.all()
    return render(request, 'deals/admin_promotions.html', {'promotions': promotions})


@login_required
@user_passes_test(is_admin)
def admin_promotion_add(request):
    if request.method == 'POST':
        form = PromotionAdminForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_promotions')
    else:
        form = PromotionAdminForm()
    
    return render(request, 'deals/admin_promotion_edit.html', {'form': form, 'title': 'Добавить акцию'})


@login_required
@user_passes_test(is_admin)
def admin_promotion_edit(request, promotion_id):
    promotion = get_object_or_404(Promotion, id=promotion_id)
    
    if request.method == 'POST':
        form = PromotionAdminForm(request.POST, instance=promotion)
        if form.is_valid():
            form.save()
            return redirect('admin_promotions')
    else:
        form = PromotionAdminForm(instance=promotion)
    
    return render(request, 'deals/admin_promotion_edit.html', {'form': form, 'title': 'Редактировать акцию', 'promotion': promotion})


@login_required
@user_passes_test(is_admin)
def admin_promotion_delete(request, promotion_id):
    promotion = get_object_or_404(Promotion, id=promotion_id)
    if request.method == 'POST':
        promotion.delete()
        return redirect('admin_promotions')
    
    return render(request, 'deals/admin_promotion_delete.html', {'promotion': promotion})

@login_required
@user_passes_test(is_admin)
def admin_news(request):
    """Управление новостями"""
    news_list = News.objects.all()
    return render(request, 'deals/admin_news.html', {'news_list': news_list})


@login_required
@user_passes_test(is_admin)
def admin_news_add(request):
    """Добавление новости"""
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_news')
    else:
        form = NewsForm()
    
    return render(request, 'deals/admin_news_edit.html', {'form': form, 'title': 'Добавить новость'})


@login_required
@user_passes_test(is_admin)
def admin_news_edit(request, news_id):
    """Редактирование новости"""
    news = get_object_or_404(News, id=news_id)
    
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=news)
        if form.is_valid():
            form.save()
            return redirect('admin_news')
    else:
        form = NewsForm(instance=news)
    
    return render(request, 'deals/admin_news_edit.html', {'form': form, 'title': 'Редактировать новость', 'news': news})


@login_required
@user_passes_test(is_admin)
def admin_news_delete(request, news_id):
    """Удаление новости"""
    news = get_object_or_404(News, id=news_id)
    if request.method == 'POST':
        news.delete()
        return redirect('admin_news')
    
    return render(request, 'deals/admin_news_delete.html', {'news': news})

from cars.models import CarReview

@login_required
@user_passes_test(is_admin)
def admin_reviews(request):
    """Управление отзывами"""
    reviews = CarReview.objects.select_related('car', 'user').all()
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        reviews = reviews.filter(status=status_filter)
    
    context = {
        'reviews': reviews,
        'status_filter': status_filter,
        'status_choices': CarReview.STATUS_CHOICES,
    }
    return render(request, 'deals/admin_reviews.html', context)


@login_required
@user_passes_test(is_admin)
def admin_review_update(request, review_id):
    """Изменение статуса отзыва"""
    review = get_object_or_404(CarReview, id=review_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(CarReview.STATUS_CHOICES):
            review.status = new_status
            review.save()
        return redirect('admin_reviews')
    
    return render(request, 'deals/admin_review_update.html', {'review': review})

@login_required
@user_passes_test(is_admin)
def admin_feedback(request):
    """Просмотр сообщений обратной связи"""
    messages_list = Feedback.objects.all()
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        messages_list = messages_list.filter(status=status_filter)
    
    context = {
        'messages_list': messages_list,
        'status_filter': status_filter,
        'status_choices': Feedback.STATUS_CHOICES,
    }
    return render(request, 'deals/admin_feedback.html', context)


@login_required
@user_passes_test(is_admin)
def admin_feedback_update(request, feedback_id):
    """Изменить статус сообщения"""
    feedback = get_object_or_404(Feedback, id=feedback_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Feedback.STATUS_CHOICES):
            feedback.status = new_status
            feedback.save()
        return redirect('admin_feedback')
    
    return render(request, 'deals/admin_feedback_update.html', {'feedback': feedback})