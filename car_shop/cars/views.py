from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Avg
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Car, CarReview
from .forms import CarFilterForm, CarReviewForm

def index(request):
    """Главная страница"""
    featured_cars = Car.objects.filter(is_sold=False).order_by('-created_at')[:8]
    return render(request, 'cars/index.html', {
        'featured_cars': featured_cars,
    })

def catalog(request):
    """Страница каталога"""
    cars = Car.objects.filter(is_sold=False)
    form = CarFilterForm(request.GET or None)
    
    if form.is_valid():
        data = form.cleaned_data
        
        # Поиск по марке и модели
        if data.get('search'):
            cars = cars.filter(
                Q(brand__name__icontains=data['search']) |
                Q(model__icontains=data['search'])
            )
        
        # Фильтр по происхождению
        if data.get('origin'):
            cars = cars.filter(origin=data['origin'])
        
        # Фильтр по размеру
        if data.get('body_type'):
            cars = cars.filter(body_type=data['body_type'])
        
        # Фильтр по цене
        if data.get('min_price'):
            cars = cars.filter(price__gte=data['min_price'])
        if data.get('max_price'):
            cars = cars.filter(price__lte=data['max_price'])
    
    return render(request, 'cars/catalog.html', {
        'cars': cars,
        'form': form,
    })

def car_detail(request, car_id):
    """Детальная страница автомобиля"""
    car = get_object_or_404(Car, id=car_id)
    reviews = car.reviews.filter(status='approved')
    review_form = CarReviewForm() if request.user.is_authenticated else None
    
    if request.method == 'POST' and request.user.is_authenticated:
        review_form = CarReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.car = car
            review.user = request.user
            review.status = 'pending'  # Все отзывы на модерацию
            review.save()
            messages.success(request, 'Ваш отзыв отправлен на модерацию!')
            return redirect('car_detail', car_id=car.id)
    
    return render(request, 'cars/car_detail.html', {
        'car': car,
        'reviews': reviews,
        'review_form': review_form,
    })

from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Avg
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Car, CarReview
from .forms import CarFilterForm, CarReviewForm
from deals.models import Order, News, NewsLike, NewsComment, Feedback
from deals.forms import OrderForm, NewsCommentForm, UserRegisterForm, UserLoginForm


def index(request):
    """Главная страница"""
    featured_cars = Car.objects.filter(is_sold=False).order_by('-created_at')[:8]
    return render(request, 'cars/index.html', {
        'featured_cars': featured_cars,
    })


def catalog(request):
    """Страница каталога"""
    cars = Car.objects.filter(is_sold=False)
    form = CarFilterForm(request.GET or None)
    
    if form.is_valid():
        data = form.cleaned_data
        
        if data.get('search'):
            cars = cars.filter(
                Q(brand__name__icontains=data['search']) |
                Q(model__icontains=data['search'])
            )
        
        if data.get('origin'):
            cars = cars.filter(origin=data['origin'])
        
        if data.get('body_type'):
            cars = cars.filter(body_type=data['body_type'])
        
        if data.get('min_price'):
            cars = cars.filter(price__gte=data['min_price'])
        if data.get('max_price'):
            cars = cars.filter(price__lte=data['max_price'])
    
    return render(request, 'cars/catalog.html', {
        'cars': cars,
        'form': form,
    })


def car_detail(request, car_id):
    """Детальная страница автомобиля"""
    car = get_object_or_404(Car, id=car_id)
    reviews = car.reviews.filter(status='approved')
    review_form = CarReviewForm() if request.user.is_authenticated else None
    
    if request.method == 'POST' and request.user.is_authenticated:
        review_form = CarReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.car = car
            review.user = request.user
            review.status = 'pending'
            review.save()
            messages.success(request, 'Ваш отзыв отправлен на модерацию!')
            return redirect('car_detail', car_id=car.id)
    
    return render(request, 'cars/car_detail.html', {
        'car': car,
        'reviews': reviews,
        'review_form': review_form,
    })


def register(request):
    """Регистрация пользователя"""
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('index')
    else:
        form = UserRegisterForm()
    
    return render(request, 'cars/register.html', {'form': form})


def user_login(request):
    """Вход пользователя"""
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            next_url = request.GET.get('next', '')
            if next_url:
                return redirect(next_url)
            return redirect('index')
    else:
        form = UserLoginForm()
    
    return render(request, 'cars/login.html', {'form': form})


def user_logout(request):
    """Выход"""
    logout(request)
    messages.success(request, 'Вы вышли из системы')
    return redirect('index')


def buy_car(request, car_id):
    """Покупка автомобиля"""
    car = get_object_or_404(Car, id=car_id, is_sold=False)
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.car = car
            if request.user.is_authenticated:
                order.user = request.user
            order.save()
            messages.success(request, 'Заявка отправлена! Наш менеджер свяжется с вами.')
            return redirect('order_success')
    else:
        initial_data = {}
        if request.user.is_authenticated:
            initial_data = {
                'customer_name': request.user.get_full_name() or request.user.username,
                'customer_email': request.user.email,
            }
        form = OrderForm(initial=initial_data)
    
    return render(request, 'cars/order_form.html', {
        'car': car,
        'form': form,
    })


def order_success(request):
    return render(request, 'cars/order_success.html')


def news_list(request):
    """Список новостей"""
    news_list = News.objects.filter(is_published=True)
    return render(request, 'cars/news_list.html', {'news_list': news_list})


def news_detail(request, news_id):
    """Детальная страница новости"""
    news = get_object_or_404(News, id=news_id, is_published=True)
    news.views += 1
    news.save()
    
    user_liked = False
    if request.user.is_authenticated:
        user_liked = NewsLike.objects.filter(news=news, user=request.user).exists()
    
    comments = news.comments.filter(is_approved=True)
    comment_form = NewsCommentForm()
    
    context = {
        'news': news,
        'user_liked': user_liked,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'cars/news_detail.html', context)


@login_required(login_url='/auth/login/')
@require_POST
def like_news(request, news_id):
    """Обработка лайков"""
    news = get_object_or_404(News, id=news_id)
    like = NewsLike.objects.filter(news=news, user=request.user).first()
    
    if like:
        like.delete()
        liked = False
    else:
        NewsLike.objects.create(news=news, user=request.user)
        liked = True
    
    return JsonResponse({
        'liked': liked,
        'likes_count': news.likes.count()
    })


@login_required(login_url='/auth/login/')
@require_POST
def add_comment(request, news_id):
    """Добавление комментария"""
    news = get_object_or_404(News, id=news_id)
    form = NewsCommentForm(request.POST)
    
    if form.is_valid():
        comment = form.save(commit=False)
        comment.news = news
        comment.user = request.user
        comment.save()
        
        return JsonResponse({
            'success': True,
            'comment': {
                'username': comment.user.username,
                'text': comment.text,
                'created_at': comment.created_at.strftime('%d.%m.%Y %H:%M'),
            }
        })
    
    return JsonResponse({'success': False, 'errors': form.errors}, status=400)


def about(request):
    """Страница 'О нас'"""
    shops = [
        {
            'name': 'Магазин подержанных автомобилей Центральный',
            'address': 'г. Москва, ул. Автомобильная, д. 10',
            'phone': '+7 (495) 123-45-67',
            'email': 'central@autoshop.ru',
            'lat': "55.222883",
            'lng': "36.623730",
            'work_time': 'Пн-Пт: 9:00-20:00, Сб: 10:00-18:00',
            'description': 'Главный офис и выставочный зал'
        },
        {
            'name': 'Магазин подержанных автомобилей Северный',
            'address': 'г. Москва, Ленинградское шоссе, д. 25',
            'phone': '+7 (495) 234-56-78',
            'email': 'north@autoshop.ru',
            'lat': "55.828015",
            'lng': "37.489401",
            'work_time': 'Пн-Вс: 10:00-21:00',
            'description': 'Автосалон и сервисный центр'
        },
        {
            'name': 'Магазин подержанных автомобилей Южный',
            'address': 'г. Москва, Варшавское шоссе, д. 148',
            'phone': '+7 (495) 345-67-89',
            'email': 'south@autoshop.ru',
            'lat': '55.601020',
            'lng': '37.602526',
            'work_time': 'Пн-Сб: 9:00-20:00',
            'description': 'Крупнейший автосалон'
        },
        {
            'name': 'Магазин подержанных автомобилей Восточный',
            'address': 'г. Москва, Щелковское шоссе, д. 75',
            'phone': '+7 (495) 456-78-90',
            'email': 'east@autoshop.ru',
            'lat': "55.810966",
            'lng': "37.801080",
            'work_time': 'Ежедневно: 10:00-20:00',
            'description': 'Автосалон и сервис'
        },
    ]
    
    company_info = {
        'name': 'Магазин подержанных автомобилей',
        'full_name': 'Официальный дилер подержанных автомобилей',
        'inn': '1234567890',
        'ogrn': '1234567890123',
        'legal_address': '125000, г. Москва, ул. Автомобильная, д. 10, офис 501',
        'phone': '+7 (495) 123-45-67',
        'email': 'info@autoshop.ru',
        'support_email': 'support@autoshop.ru',
        'work_time': 'Пн-Пт: 9:00-20:00, Сб: 10:00-18:00, Вс: выходной',
    }
    
    context = {
        'shops': shops,
        'company': company_info,
    }
    return render(request, 'cars/about.html', context)


def feedback_submit(request):
    """Обработка формы обратной связи"""
    if request.method == 'POST':
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        message = request.POST.get('message', '')
        
        if name and email and message:
            Feedback.objects.create(
                name=name,
                email=email,
                message=message
            )
            messages.success(request, 'Ваше сообщение отправлено!')
        else:
            messages.error(request, 'Пожалуйста, заполните все поля.')
    
    return redirect('about')